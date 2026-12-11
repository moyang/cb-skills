//========================================================================
// ex2_bits_ops.rs
//========================================================================
// Canonical Rust example demonstrating Batten / Cornell BRG Rust style:
// 2-space indentation, 74-column 4-tier banners, tabular vertical
// alignment, compile-time layout checks, and documented safety bounds.
//
// Author : yo96
//   Date : Dec 10, 2026

use std::cmp::Ordering;

//------------------------------------------------------------------------
// Constants & Types
//------------------------------------------------------------------------

pub const MAX_NBITS : u16   = 1023;  // Upper bitwidth bound (< 1024)
const     MAX_LIMBS : usize = 16;    // ceil( 1023 / 64 ) == 16

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CompareOp {
  Eq,
  Ne,
  Lt,
  Le,
  Gt,
  Ge,
}

#[derive(Clone, Debug)]
struct WideData {
  val  : Box<[u64]>,
  next : Box<[u64]>,
}

#[derive(Clone, Debug)]
enum BitsInner {
  Narrow { nbits: u16, val: u64, next: u64 },
  Wide   { nbits: u16, data: Box<WideData> },
}

#[derive(Clone, Debug)]
pub struct Bits {
  inner : BitsInner,
}

// Compile-time layout guarantee: narrow Bits fits in 24 bytes (zero heap)
const _: () = assert!( std::mem::size_of::<Bits>() == 24 );

//------------------------------------------------------------------------
// Bitmask & Multi-Limb Helpers
//------------------------------------------------------------------------

#[inline(always)]
pub fn mask64( nbits: u16 ) -> u64 {
  debug_assert!( nbits >= 1 && nbits <= 64 );
  if nbits >= 64 {
    u64::MAX
  } else {
    ( 1u64 << nbits ) - 1
  }
}

pub fn wide_add( a: &[u64], b: &[u64], nbits: u16 ) -> Box<[u64]> {
  let k     = a.len();
  let mut r = vec![0u64; k].into_boxed_slice();
  let mut c = 0u128;

  // Ripple-carry add across limbs
  for i in 0..k {
    let sum = ( a[i] as u128 ) + ( b[i] as u128 ) + c;
    r[i]    = sum as u64;
    c       = sum >> 64;
  }

  // Mask excess upper bits in the top limb
  let rem = nbits % 64;
  if rem != 0 {
    r[k - 1] &= ( 1u64 << rem ) - 1;
  }
  r
}

//------------------------------------------------------------------------
// Bits Implementation
//------------------------------------------------------------------------

impl Bits {

  //----------------------------------------------------------------------
  // Constructors & Accessors
  //----------------------------------------------------------------------

  pub fn from_u64( nbits: u16, val: u64 ) -> Self {
    debug_assert!( nbits >= 1 && nbits <= 64 );
    Bits {
      inner: BitsInner::Narrow {
        nbits,
        val  : val & mask64( nbits ),
        next : 0,
      },
    }
  }

  pub fn from_wide( nbits: u16, val: Box<[u64]> ) -> Self {
    debug_assert!( nbits > 64 && nbits <= MAX_NBITS );
    let k = val.len();
    Bits {
      inner: BitsInner::Wide {
        nbits,
        data: Box::new( WideData {
          val,
          next: vec![0u64; k].into_boxed_slice(),
        } ),
      },
    }
  }

  pub fn nbits( &self ) -> u16 {
    match &self.inner {
      BitsInner::Narrow { nbits, .. } => *nbits,
      BitsInner::Wide   { nbits, .. } => *nbits,
    }
  }

  //----------------------------------------------------------------------
  // Comparisons & Simulation Flip
  //----------------------------------------------------------------------

  pub fn compare_u64( &self, rhs: u64, op: CompareOp ) -> bool {
    let lhs = match &self.inner {
      BitsInner::Narrow { val, .. } => *val,
      BitsInner::Wide   { data, .. } => data.val[0],
    };
    let ord = lhs.cmp( &rhs );

    match op {
      CompareOp::Eq => ord == Ordering::Equal,
      CompareOp::Ne => ord != Ordering::Equal,
      CompareOp::Lt => ord == Ordering::Less,
      CompareOp::Le => ord != Ordering::Greater,
      CompareOp::Gt => ord == Ordering::Greater,
      CompareOp::Ge => ord != Ordering::Less,
    }
  }

  pub fn flip( &mut self ) {
    match &mut self.inner {
      BitsInner::Narrow { val, next, .. } => {
        *val = *next;
      }
      BitsInner::Wide { data, .. } => {
        data.val.copy_from_slice( &data.next );
      }
    }
  }
}

//------------------------------------------------------------------------
// Documented Unsafe Example
//------------------------------------------------------------------------

pub fn read_first_limb( slice: &[u64] ) -> u64 {
  if slice.is_empty() || slice.len() > MAX_LIMBS {
    return 0;
  }

  // SAFETY: slice is verified non-empty immediately above
  unsafe { *slice.get_unchecked( 0 ) }
}

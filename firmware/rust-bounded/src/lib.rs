#![cfg_attr(all(feature = "no_std", not(test)), no_std)]
//! Optional, allocation-free FFI helpers. These helpers check lengths and sequence arithmetic;
//! they do not parse JSON and do not claim to make a caller's unsafe memory access safe.

pub const EMSL_MAX_FRAME_BYTES: u32 = 512;

#[cfg(all(feature = "no_std", not(test)))]
#[panic_handler]
fn emsl_panic_handler(_: &core::panic::PanicInfo<'_>) -> ! {
    loop {}
}

#[no_mangle]
pub extern "C" fn emsl_frame_length_valid(length: u32, capacity: u32) -> bool {
    length > 0 && length.saturating_add(1) <= EMSL_MAX_FRAME_BYTES && length.saturating_add(1) <= capacity
}

#[no_mangle]
pub extern "C" fn emsl_sequence_gap(previous: u32, current: u32) -> u32 {
    if current > previous && current - previous > 1 { current - previous - 1 } else { 0 }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn accepts_boundary_and_rejects_overflow() {
        assert!(emsl_frame_length_valid(511, 512));
        assert!(!emsl_frame_length_valid(512, 513));
        assert!(!emsl_frame_length_valid(0, 1));
        assert!(!emsl_frame_length_valid(12, 12));
    }
    #[test] fn reports_sequence_gap() {
        assert_eq!(emsl_sequence_gap(4, 5), 0);
        assert_eq!(emsl_sequence_gap(4, 8), 3);
    }
}

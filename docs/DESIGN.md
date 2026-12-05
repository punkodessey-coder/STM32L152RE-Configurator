# Design notes

## Exact target
STM32L152RET6, LQFP64. The physical pin map in `app.js` follows Figure 3 / Table 8 in ST DS10002.

## Validation boundary
The app currently detects multiple logical assignments to one pad. It does not yet verify AF number, peripheral signal availability on a pad, ADC channel availability, debug/JTAG reservation, oscillator conflicts, package-specific remapping or electrical restrictions. Those require a complete, reviewed device database.

## Next implementation milestones
- Import the complete DS10002 Table 8 AF and additional-function matrix for LQFP64.
- Model AF selection and alternate-function register value explicitly.
- Add peripheral-specific required signal sets and clock dependencies.
- Generate HAL init functions only after the mapping database is complete.
- Add tests comparing all package pin numbers/names against DS10002.

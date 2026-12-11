### Assumptions

1. **Duplicate Pincodes:** If a pincode appears more than once in the CSV, the stricter COD rule will be applied to ensure cash is not collected where it is restricted. For example, pincode `411001` appears in both row 27 (`cod_allowed = Y`, `max_cod = 10000`) and row 28 (`cod_allowed = N`, `max_cod = 0`). Therefore, it will be treated as serviceable, but COD will be disabled (`cod_allowed = N`, `max_cod = 0`).

2. **Unserviceable Areas Cannot Allow COD:** If `serviceable = N`, delivery is unavailable, and COD will automatically be rejected regardless of the other column values. For example, pincodes `560023` (row 10) and `560999` (row 30) have `serviceable = N` even though `cod_allowed = Y`. The API will return `serviceable: false` and `cod_allowed: false`.

3. **Blank max_cod Limit:** If a pincode is serviceable and COD is enabled (`cod_allowed = Y`), but `max_cod` is empty, the COD limit will default to `0`. This ensures that any positive COD amount is rejected. For example, pincode `411045` (row 29) has a blank `max_cod`, so a request with `cod_amount = 500` will be rejected.

4. **COD Disabled Overrides max_cod:** If `cod_allowed = N`, COD will be blocked for any positive order amount, regardless of the value specified in `max_cod`. For example, pincode `560014` (row 2) has `cod_allowed = N` and `max_cod = 25000`. A request with `cod_amount = 1000` will still be rejected.

5. **Unknown Pincodes and Invalid Inputs:** Any valid 6-digit pincode that is not present in `p4_pincodes.csv` will be treated as unserviceable. The API will return HTTP 200 with `serviceable: false` and `cod_allowed: false`. Invalid inputs, such as pincodes that are not exactly 6 digits or negative `cod_amount` values, will return HTTP 400. For example, pincode `560034`, which is absent from the CSV, will return `serviceable: false` and `cod_allowed: false` with a clear reason.
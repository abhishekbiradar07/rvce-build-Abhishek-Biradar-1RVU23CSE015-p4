# Assumptions

1. **Duplicate pincodes:** If a pincode appears more than once in the CSV, I will apply the stricter COD rule so we do not collect cash where it is restricted.  
   *Example:* Pincode `411001` shows up in both row 27 (`cod_allowed = Y`, `max_cod = 10000`) and row 28 (`cod_allowed = N`, `max_cod = 0`), so I will treat it as `serviceable = Y` with COD disabled (`cod_allowed = N`, `max_cod = 0`).

2. **Unserviceable areas cannot allow COD:** Whenever `serviceable` is `N`, delivery is not available at all, so COD is automatically rejected regardless of the other columns.  
   *Example:* Pincode `560023` (row 10) and `560999` (row 30) have `serviceable = N` even though `cod_allowed` is marked `Y`, so the API will return `serviceable: false` and `cod_allowed: false`.

3. **Blank `max_cod` limit:** If a pincode is serviceable and allows COD (`Y`) but `max_cod` is left empty, I will treat the allowed COD cap as `0` so any order with a positive COD amount is rejected safely.  
   *Example:* Pincode `411045` (row 29) has `cod_allowed = Y` and a blank `max_cod`, so a request with `cod_amount=500` will return `cod_allowed: false`.

4. **COD disabled overrides `max_cod`:** When `cod_allowed` is `N`, cash on delivery is blocked for any positive order amount even if a number is present in `max_cod`.  
   *Example:* Pincode `560014` (row 2) has `cod_allowed = N` alongside `max_cod = 25000`, so querying `cod_amount=1000` will return `cod_allowed: false`.

5. **Unknown pincodes and invalid inputs:** Any valid 6-digit pincode not listed in `p4_pincodes.csv` is treated as unserviceable (HTTP 200 with `serviceable: false`), while invalid formats (not 6 digits or negative `cod_amount`) return HTTP 400.  
   *Example:* Querying `pincode=560034` (which is absent from the CSV) returns `serviceable: false` and `cod_allowed: false` with a clear reason.
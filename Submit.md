# Submission — P4: Pincode Serviceability API

## How to run
Install the dependencies and start the server in one command:
```bash
pip install -r requirements.txt && python app.py
```

Open this exact URL in a browser to test it:
`http://127.0.0.1:5000/serviceability?pincode=560020&cod_amount=1200`

## My first prompt
- **Tool:** Kiro
- **Exact prompt:**
> Create a simple Python Flask API in `app.py` (with `requirements.txt` listing `flask`) that loads `p4_pincodes.csv` from the same directory using a relative path.
>
> Add one endpoint: `GET /serviceability?pincode=<pincode>&cod_amount=<amount>` returning JSON with `pincode`, `serviceable` (bool), `cod_allowed` (bool), and `reason` (string when false, null when true).
>
> Follow all rules in `ASSUMPTIONS.md`:

## Assumptions I made
### Assumptions

1. **Duplicate Pincodes:** If a pincode appears more than once in the CSV, the stricter COD rule will be applied to ensure cash is not collected where it is restricted. For example, pincode `411001` appears in both row 27 (`cod_allowed = Y`, `max_cod = 10000`) and row 28 (`cod_allowed = N`, `max_cod = 0`). Therefore, it will be treated as serviceable, but COD will be disabled (`cod_allowed = N`, `max_cod = 0`).

2. **Unserviceable Areas Cannot Allow COD:** If `serviceable = N`, delivery is unavailable, and COD will automatically be rejected regardless of the other column values. For example, pincodes `560023`  and `560999` have `serviceable = N` even though `cod_allowed = Y`. The API will return `serviceable: false` and `cod_allowed: false`.

3. **Blank max_cod Limit:** If a pincode is serviceable and COD is enabled (`cod_allowed = Y`), but `max_cod` is empty, the COD limit will default to `0`. This ensures that any positive COD amount is rejected. For example, pincode `411045` (row 29) has a blank `max_cod`, so a request with `cod_amount = 500` will be rejected.

4. **COD Disabled Overrides max_cod:** If `cod_allowed = N`, COD will be blocked for any positive order amount, regardless of the value specified in `max_cod`. For example, pincode `560014` (row 2) has `cod_allowed = N` and `max_cod = 25000`. A request with `cod_amount = 1000` will still be rejected.

5. **Unknown Pincodes and Invalid Inputs:** Any valid 6-digit pincode that is not present in `p4_pincodes.csv` will be treated as unserviceable. The API will return HTTP 200 with `serviceable: false` and `cod_allowed: false`. Invalid inputs, such as pincodes that are not exactly 6 digits or negative `cod_amount` values, will return HTTP 400. For example, pincode `560034`, which is absent from the CSV, will return `serviceable: false` and `cod_allowed: false` with a clear reason.

## One thing the AI got wrong and how I caught it
When checking the generated `app.py`, I noticed two subtleties: first, Kiro wrapped the COD checks inside `if amount > 0:`, which means querying `cod_amount=0` on a COD-disabled pincode like `560014` returns `cod_allowed: true` (treating zero-COD orders as prepaid-equivalent rather than strictly checking `rec["cod_allowed"]`). Second, Kiro added extra `/` and `/favicon.ico` routes even though I asked for a single `/serviceability` endpoint. I caught both by inspecting `app.py` and opening the root URL in the browser.

## One bug I hit and how I fixed it
When starting the server and opening `http://127.0.0.1:5000/` in the browser, I initially got the root usage JSON instead of the serviceability payload because I omitted the `/serviceability` path and query parameters (`?pincode=560020&cod_amount=1200`). Additionally, testing blank `max_cod` values (such as row 29 `411045`) confirmed the need to wrap `Decimal` conversion in a helper (`_parse_cap`) returning `0` on `InvalidOperation` so startup does not crash on empty strings.

## What I would do with more time
- Add automated `pytest` unit tests covering every edge-case row in `p4_pincodes.csv` (`411001`, `411045`, `560023`, `560014`, `560034`, and `cod_amount=0` boundary checks).
- Reload `p4_pincodes.csv` dynamically when the file's modification timestamp changes so updates do not require restarting the Flask process.
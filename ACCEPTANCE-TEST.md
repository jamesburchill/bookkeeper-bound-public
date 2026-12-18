# Check your Bookkeeper Bound installation

Follow [Install](INSTALL.md) in a new terminal and an empty demo workspace. Keep all integration settings unset. Run the native tests before starting the server. Expect OK. Open the local link, unlock privately and check that four records appear and the scheduler is active.

1. Open Pine & Finch and compare the original CAD 38.42 against the proposed value.
2. Approve it. Export Excel and open the file. Expect a header and four rows.
3. Correct the amount to 39.42 and export again. Check the new workbook and confirm the earlier file remains unchanged.

Stop with Ctrl+C and run `.venv/bin/python app.py serve` again with the same DATA_DIR. Unlock and check that the change survived. Do not run init or demo again. Check that no external message was sent. A preview is local.

If anything differs, record the release, Python version, failed step and sanitized error. See [Troubleshooting](TROUBLESHOOTING.md). Do not share a key, email, database or document.

## Optional integration checks

Use the [Postmark guide](POSTMARK-SETUP.md) for this separate trial in a fresh non-demo workspace.

Enter a synthetic receipt dated in the previous calendar month. Approve it and wait for the monthly workbook link. Keep ATTACH_WORKBOOK unset unless you intend to send the entire spreadsheet. There is one automatic export per month, so use a fresh workspace for another trial.

The unit tests mock outbound calls. A successful API response does not prove inbox delivery.

For inbound, run the [signed-message check](INBOUND-EMAIL.md) separately. The automated tests use temporary signing keys and simulated DNS and HTTP. Only a real provider trial can verify your public proxy, sender and DNS.

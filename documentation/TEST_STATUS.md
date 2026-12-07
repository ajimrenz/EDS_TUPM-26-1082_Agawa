# Test status

Eight automated pipeline tests passed, including filter and duplicate handling, sample statistics, QC and invalid-value exclusion, insufficient records, and generation of PNG/HTML outputs. The Flask test module was skipped because the required Flask stack was unavailable in the analysis environment. Browser playback, authentication, responsive layout, and fresh Windows setup must be verified locally. The five annual files were analyzed separately from the artificial test fixtures.

See PIPELINE_TEST_LOG.txt and outputs/tables/summary.json for the actual run results and processing time. Timing is from CSV loading through plot and numerical output creation, excluding final file publication and browser rendering.

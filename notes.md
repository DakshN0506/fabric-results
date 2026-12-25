# AI corrections
- Claude's first pip freeze command would have saved requirements.txt in the wrong text format on Windows PowerShell. Switched to Out-File with ascii encoding.
- Gemini returned a 503 (overloaded) during setup. Added retries, a backup model and a manual fallback to the plan.

# Time log
- Setup (step 0): not counted in the build
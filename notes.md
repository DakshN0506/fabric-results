# AI corrections
- Claude's first pip freeze command would have saved requirements.txt in the wrong text format on Windows PowerShell. Switched to Out-File with ascii encoding.
- Gemini returned a 503 (overloaded) during setup. Added retries, a backup model and a manual fallback to the plan.
- Claude's first reading-level formula needed a word list downloaded on first run, which could fail on another computer. Switched to one that works offline.
- The checker catches wrong numbers, sources and directions, but not every wrong meaning (like saying a high result is "in the usual range"). The doctor review covers that.
- I found that the chat sent "Is 7.2 good?" to the doctor, which added work instead of saving it. Claude's checker treated "higher than the usual range" as "went up". I also had it refuse off-topic questions, add usage limits and give fuller answers.

# Time log
- Setup (step 0): not counted in the build

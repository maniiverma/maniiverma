# XYPHRON profile installation

The public profile repository already exists at https://github.com/maniiverma/maniiverma. Back it up before replacing the current README.

## Browser method

1. Extract the ZIP. Open the inner `maniiverma` directory.
2. On GitHub, open your existing public profile repository `maniiverma/maniiverma`.
3. Select **Add file → Upload files** and upload README.md, INSTALL.md and the assets, scripts and .github directories while preserving paths. If the browser skips hidden folders, use the Git method below.
4. Review changes, then commit to the default branch. Your profile will display automatically.
5. Go to **Actions**, enable workflows if prompted, select **Refresh verified GitHub statistics**, then **Run workflow**. Repeat for **Generate contribution snake**.
6. If GitHub blocks write permissions, check Settings → Actions → General → Workflow permissions and branch protection; permit writes for these workflows only as applicable.
7. Check the Actions logs and your profile. The snake workflow publishes both SVGs to the output branch as well as updating the README-local versions.

## Kali Linux method (recommended)
Run from the directory containing the extracted folder:
```bash
git clone https://github.com/maniiverma/maniiverma.git maniiverma-profile
cp -a maniiverma/. maniiverma-profile/
cd maniiverma-profile
git status
git add README.md INSTALL.md assets scripts .github
git commit -m "Launch XYPHRON cybersecurity profile"
git push
```
Authenticate using your normal GitHub credentials or SSH setup. Never commit tokens.

## Notes
- SVGs are self-contained; no external card service or fonts needed.
- The initial snake is an original animated sweep over the verified contribution grid. Platane/snk replaces it with its contribution-eating snake after the first workflow run.
- Local statistics use owned public repos; code-byte proportions exclude forks. Contribution breakdown is shown only when the authenticated GraphQL API returns it.
- Contributions are retrieved from the public calendar, with authenticated GraphQL fallback; if both fail the calendar clearly reports unavailable. No skill percentages or official rank are implied.
- GitHub sanitizes README HTML and renders SVGs as images: hover, CSS/SMIL effects and reduced-motion support can vary with browser/proxy. Static content remains readable; local SVG image links include cache-busting parameters.
- Profile view counter is disabled by default. No unverifiable social links are included.

# resume -> TECHCOM vault (OSINT + git PR-ref forensics)

Resume links to github.com/Dave-Synthmort. His GitHub profile (in scope: "accounts
it links to") lists 2 repos not mentioned on the resume: scheduler-utils and genesis.
genesis's README: "Formerly TECHCOM (internal codename)" - matches the resume's
"Project TECHCOM ... Details under NDA" exactly.

genesis has an unmerged PR, invisible via normal branch listing:
  git fetch origin refs/pull/1/head:pr1
Its middle commit ("oops") deletes a .env file added one commit earlier - a classic
add-then-revert leak - containing:
  TECHCOM_RELEASE_KEY=sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e

genesis/vault.py's unseal() docstring: "key: a date, DDMMYYYY. (Same one as always.)"
Resume: "Born 29 Aug 1997" -> key = 29081997. Matches genesis/config.py's
DAY_ZERO = "1997-08-29T02:14:00".

Fed into the real unseal() function - HMAC tag verified (no ValueError) - decrypting to:
Shaastra{end.of.the.world.secret}

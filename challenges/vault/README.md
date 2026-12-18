# Shaastra Legacy Vault (MD5 magic hash)
PHP app with a single POST field `password`. Page comment: "The system hash is
currently set to figure it out" + "ENCRYPTION: MD5 (DEPRECATED)" hinted at PHP's
loose `==` comparison bug: if `md5($input) == $stored_hash` uses `==` and the
stored hash is of the form `0e<digits>`, PHP casts both sides to float and
`0e<digits> == 0`, so any password whose MD5 is also `0e<digits>` matches,
regardless of the real password.

Tested four known "magic hash" preimages (verified locally with hashlib first):
  240610708 -> 0e462097431906509019562988736854
  QNKCDZO   -> 0e830400451993494058024219903391
  aabg7XSs  -> 0e087386482136013740957780965295
  aabC9RqS  -> 0e041022518165728065344349536299

All four produced: "Access Granted! Welcome back. Flag: Shaastra{w0w_u_g03_y03r_a45w3r}"
vs. baseline wrong password: "Access Denied! Incorrect password."

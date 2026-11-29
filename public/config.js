/* Deployment settings. These two values are safe to publish: the key is Supabase's public
   ("anon" or "publishable") key, and every table is protected by row-level security.
   Leave both empty to run without an account; progress then stays in this browser only. */
window.BLANKFILE_CONFIG = window.BLANKFILE_CONFIG || {
  supabaseUrl: "",
  supabaseKey: ""
};

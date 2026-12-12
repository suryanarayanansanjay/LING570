universe   = vanilla
executable = ./check_hmm.sh
getenv     = true
transfer_executable = false
log        = check_hmm.log
error      = check_hmm.$(Process).error
arguments  = "2g_hmm 2g_hmm.warning"
queue
arguments  = "/dropbox/26-27/570/hw4/examples/3g_hmm_0.1_0.7_0.2 3g_hmm_0.1_0.7_0.2.warning"
queue

universe   = vanilla
executable = ./ner.sh
arguments  = "ned.train ned.testa /mnt/dropbox/26-27/570/hw6/gazetteer_nld.txt ner_results.txt"
output     = ner.out
error      = ner.error
log        = ner.log
getenv     = true
request_memory = 4096
transfer_executable = false
queue

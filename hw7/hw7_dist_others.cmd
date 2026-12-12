universe   = vanilla
executable = ./hw7_dist_similarity.sh
getenv     = true
request_memory = 2048
transfer_executable = false
log        = hw7_dist_others.log
error      = hw7_dist_others.$(Process).error
arguments  = "2 PMI /mnt/dropbox/26-27/570/hw7/mc_similarity.txt hw7_sim_2_PMI_output.txt"
queue
arguments  = "10 PMI /mnt/dropbox/26-27/570/hw7/mc_similarity.txt hw7_sim_10_PMI_output.txt"
queue

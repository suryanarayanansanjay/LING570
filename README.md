# LING 570: Shallow Processing Techniques for NLP

My homework for LING 570 (University of Washington, Autumn 2026). Each folder holds one assignment: the code, the condor `.cmd` files used to run it on patas, the output files I submitted, and the write-up (`readme.pdf`, or `hw.pdf` for the written-only assignments, with its LaTeX source).

| Folder | Topic |
|---|---|
| [hw1](hw1) | Patas setup: vocabulary counting script; probability and FSA warm-up questions |
| [hw2](hw2) | FSAs and FSTs: hand-built machines, a DFA acceptor, and a regular grammar → FSA converter |
| [hw3](hw3) | N-gram language models: counting, building an LM, and interpolated perplexity on WSJ |
| [hw4](hw4) | HMMs: building a bigram POS-tagging HMM and checking HMM files |
| [hw5](hw5) | Viterbi decoding and trigram HMM POS tagging |
| [hw6](hw6) | Named entity recognition for Dutch with a CRF; Viterbi as dynamic programming |
| [hw7](hw7) | Word similarity: count-based (FREQ / PPMI) vectors vs. word2vec CBOW |
| [hw8](hw8) | Math for neural networks (written) |
| [hw9](hw9) | word2vec, embeddings and neural networks (written) |
| [hw10](hw10) | RNNs, LSTMs, and CTC / RNN-T for speech recognition (written) |

The `.sh` scripts call the Python programs and were run on the department's patas cluster; the course data they read (under `/mnt/dropbox/26-27/570/`) is not included.

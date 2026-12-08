# src

gossip.py: our simulator of Direct, Youngest and Hybrid Diffusion from the pseudocode in Sects. 3.2 to 3.6 of the paper, with the Sect. 5.2 worst-case adversary. Standard library only. Rounds are synchronous; each host contacts one partner per round. Choices the paper leaves open (k, S, partner sampling) are stated in ../PROTOCOL.md.

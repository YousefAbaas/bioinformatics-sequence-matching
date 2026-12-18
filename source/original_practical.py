def readFasta(filename):
    genome = ''
    with open(filename, 'r') as f:
        for line in f:
            if not line[0] == '>':
                genome += line.rstrip()
    return genome

def readFastqGenome(filename):
    sequences = []
    with open(filename, 'r') as f:
        while True:
            f.readline()
            seq = f.readline().rstrip()
            f.readline()
            f.readline()
            if len(seq) == 0:
                break
            sequences.append(seq)
    return sequences, []

def naive(p, T):
    occurrences = []
    for i in range(len(T) - len(p) + 1):
        match = True
        for j in range(len(p)):
            if not T[i + j] == p[j]:
                match = False
                break
        if match == True:
            occurrences.append(i)
    return occurrences

def reverseComplement(s):
    complement = {'A': 'T', 'G': 'C', 'C': 'G', 'T': 'A', 'N': 'N'}
    rc = ''
    for base in s:
        rc = complement[base] + rc
    return rc

genome = readFasta('phix.fa')

seqs, _ = readFastqGenome('ERR266411_1.first1000.fastq')

matched = 0
n = 0
for read in seqs:
    matches = naive(read[:30], genome)
    matches.extend(naive(reverseComplement(read[:30]), genome))

    n += 1
    if not len(matches) == 0:
        matched += 1

print('%d / %d reads matched exactly!!' % (matched, n))

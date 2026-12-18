# Academic Positioning: From Informatics Engineering to Bioinformatics

## The academic story

I am a final-year Informatics Engineering student specialising in Software Engineering and Information Systems. My formal training has focused on computational thinking, programming, data handling, software design, validation, and testing. I am now beginning to apply that engineering foundation to biological data problems, with bioinformatics as a field in which I want to develop deeper scientific and computational expertise.

This repository records one concrete step in that transition: an introductory DNA sequence read-matching practical implemented in Python. It should be understood as evidence of initiative and an emerging foundation—not as evidence that I already have advanced bioinformatics or genomics expertise.

## What this project demonstrates

The practical works with a single-record FASTA reference and standard four-line FASTQ reads. It validates supported nucleotide symbols and basic record structure, generates reverse complements, and searches for exact seed occurrences in both orientations. The refactored version also provides a command-line interface, automated tests, documentation, and continuous integration.

The engineering contribution is visible in how the practical has been organised and made more reliable: input validation, explicit function responsibilities, reproducible command-line execution, tests for normal and malformed inputs, and clear documentation of algorithmic behaviour and limitations.

These are transferable computational practices. They are relevant to bioinformatics because biological-data analysis depends not only on domain knowledge, but also on careful data handling, correct algorithms, validation, reproducibility, and transparent reporting.

## What it does not demonstrate

The current program is deliberately limited. It performs naive exact seed matching; it does not implement full read alignment, mismatches or indels, quality-score-based filtering, k-mer indexing, suffix arrays, BLAST, genome assembly, biological interpretation, statistical modelling, or multi-omics analysis. The tests use small synthetic examples, and no benchmark on a real sequencing dataset or biological validation is claimed.

The repository therefore represents an initial practical application of my computing background. It is not a claim of advanced research experience, a production sequencing pipeline, or a biomedical discovery.

## Why this is a credible next step toward Systems Biology and Bioinformatics

The project gave me a practical point of contact with sequence data and raised questions that require more advanced study: how read quality should influence analysis; how exact matching differs from alignment when sequencing errors are present; how indexing changes computational efficiency; and how sequence-level results can be interpreted in a broader biological context.

The MSc in Systems Biology and Bioinformatics is the next step because I want to build on my software and computational background while acquiring the biological, mathematical, statistical, and modelling knowledge needed to analyse complex biological systems responsibly. I am not presenting the programme as a continuation of expertise I already possess; I am applying because it is the structured training through which I intend to develop that expertise.

## A realistic learning progression

Possible next steps, to be undertaken as future work and clearly separated from the current implementation, include:

1. Learning to interpret FASTQ quality scores and evaluating a documented quality-aware filtering strategy.
2. Selecting an appropriately licensed public sequencing dataset, documenting its provenance and metadata, and designing a reproducible small-scale experiment.
3. Comparing the current naive exact-search baseline with an indexed or alignment-based method using appropriate correctness checks and performance measurements.
4. Interpreting the results in their biological context, with guidance from relevant domain literature and without overstating what the data support.

None of these extensions is currently implemented in this repository.

## Application-ready description

> As a final-year Informatics Engineering student, I have begun applying my software-engineering background to biological sequence data through a Python DNA read-matching practical. I organised and extended the introductory exercise with input validation, reverse-complement handling, exact seed matching, automated tests, and reproducible documentation. The project is intentionally modest: it does not perform full read alignment or biological interpretation, and its tests use synthetic examples. Its value for me is that it marks a concrete first step from general software development toward computational biology. It has helped me identify the next skills I need to develop—such as quality-aware sequence analysis, alignment methods, statistical reasoning, and biological interpretation—which I hope to build systematically through the MSc in Systems Biology and Bioinformatics.

## Interview explanation

A concise and accurate way to explain the repository is:

> My background is in Informatics Engineering, not an undergraduate degree in biology. I wanted to start applying the computational skills I had developed to a biological-data problem, so I worked with an introductory DNA read-matching practical. I focused on making the implementation clearer and more reliable through validation, tests, and documentation, while learning how FASTA/FASTQ data and reverse-complement matching work. I understand its limitations: it is exact seed matching, not a full aligner, and I have not yet evaluated it on a real sequencing dataset. That is precisely why I see it as a starting point. I want to develop the biological and quantitative understanding needed to move from basic sequence handling to rigorous bioinformatics and systems-level analysis.

## Keep the evidence aligned

When using this repository in an application, CV, or interview:

- Describe it as an introductory educational practical that you worked to organise, refactor, test, and document. Be precise about which parts you personally implemented and which parts involved coursework material, collaboration, or AI assistance.
- Distinguish your software-engineering contribution from the original coursework exercise.
- Follow the university's and scholarship's rules on disclosing AI assistance. Do not claim sole or independent authorship for code or documentation that was generated or materially edited with AI assistance; be ready to explain and defend every component you present.
- State clearly that the current tests use synthetic data.
- Present quality-aware processing, real-dataset evaluation, indexing, and alignment as future learning directions unless and until they are implemented and verified.
- Do not use this project as evidence of advanced bioinformatics research, clinical impact, or biological discoveries.

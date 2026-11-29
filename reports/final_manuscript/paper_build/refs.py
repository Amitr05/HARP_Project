"""Reference entries for the paper. Keys match the {@key} markers in paper_src.md.

Verification status (checked in the session of 2026-10-28):
- arXiv entries (53): first-author surname and title checked against the arXiv API.
- DOI entries checked against Crossref: Chow 1970, Silver 2016, Sloman 1996, Stanovich & West 2000,
  Tversky & Kahneman 1974, Evans 2008, Anderson 1996.
- ACL Anthology entries (D19-1131, D13-1170, 2025.emnlp-industry.170) checked on the ACL Anthology.
- Web sources fetched: Stanford HAI AI Index 2025 (price claim), Reuters 22 Feb 2023, AWS ML blog
  (inference share), DataCamp and InfoQ Jev articles (titles and vendor price claims), TypeSafe blog,
  jev-ai.pro docs, Google Cloud blog (energy figures).
- Not API-checked: Kahneman 2011 (book), Wason 1966 (book chapter). These are standard references and
  should be checked against the publisher record before submission.
- Entry 'a16z' and 'pu2025' are not cited in the text; the build excludes them.
"""

# Cleanup v6 (see CHANGELOG.md and REFERENCE_VERIFICATION.md): entries re-verified against
# the source pages; 'infoq' removed (URL returned 404 and its claim could not be verified).

REFS = {
'a16z': ('a16z (2024). LLMflation: LLMs get 10x cheaper every year. Andreessen Horowitz blog.', 'https://a16z.com/llmflation-llms-are-getting-10x-cheaper-every-year/'),
'aggarwal2023': ('Aggarwal, P., Madaan, A., Anand, A., et al. (2023). AutoMix: Automatically mixing language models. NeurIPS 2024. arXiv:2310.12963.', 'https://arxiv.org/abs/2310.12963'),
'agrawal2025llmrank': ('Agrawal, S., Gupta, P. (2025). LLMRank: Understanding LLM strengths for model routing. arXiv:2510.01234.', 'https://arxiv.org/abs/2510.01234'),
'anderson': ('Anderson, J.R. (1996). ACT: A simple theory of complex cognition. American Psychologist 51(4), 355–365. doi:10.1037/0003-066x.51.4.355', 'https://doi.org/10.1037/0003-066x.51.4.355'),
'angelopoulos2021': ('Angelopoulos, A.N., Bates, S., Candès, E.J., et al. (2021). Learn then test: Calibrating predictive algorithms to achieve risk control. arXiv:2110.01052.', 'https://arxiv.org/abs/2110.01052'),
'aws': ('Guo, J., Bhavani, S. (2021). Reduce ML inference costs on Amazon SageMaker with hardware and software acceleration. AWS Machine Learning Blog, 21 May 2021.', 'https://aws.amazon.com/blogs/machine-learning/reduce-ml-inference-costs-on-amazon-sagemaker-with-hardware-and-software-acceleration/'),
'banino': ('Banino, A., Balaguer, J., Blundell, C. (2021). PonderNet: Learning to ponder. arXiv:2107.05407.', 'https://arxiv.org/abs/2107.05407'),
'barrak2025cargo': ('Barrak, A., Fourati, Y., Olchawa, M., et al. (2025). CARGO: A framework for confidence-aware routing of large language models. arXiv:2509.14899.', 'https://arxiv.org/abs/2509.14899'),
'bengio': ('Bengio, Y. (2017). The consciousness prior. arXiv:1709.08568.', 'https://arxiv.org/abs/1709.08568'),
'bowman2015': ('Bowman, S.R., Angeli, G., Potts, C., Manning, C.D. (2015). A large annotated corpus for learning natural language inference. EMNLP 2015. arXiv:1508.05326.', 'https://arxiv.org/abs/1508.05326'),
'casanueva2020': ('Casanueva, I., Temčinas, T., Gerz, D., et al. (2020). Efficient intent detection with dual sentence encoders. arXiv:2003.04807.', 'https://arxiv.org/abs/2003.04807'),
'chen2020frugalml': ('Chen, L., Zaharia, M., Zou, J. (2020). FrugalML: How to use ML prediction APIs more accurately and cheaply. NeurIPS 2020. arXiv:2006.07512.', 'https://arxiv.org/abs/2006.07512'),
'chen2023frugal': ('Chen, L., Zaharia, M., Zou, J. (2023). FrugalGPT: How to use large language models while reducing cost and improving performance. TMLR 2024. arXiv:2305.05176.', 'https://arxiv.org/abs/2305.05176'),
'chen2024': ('Chen, X., Xu, J., Liang, T., et al. (2024). Do NOT think that much for 2+3=? On the overthinking of o1-like LLMs. arXiv:2412.21187.', 'https://arxiv.org/abs/2412.21187'),
'chow1970': ('Chow, C.K. (1970). On optimum recognition error and reject tradeoff. IEEE Transactions on Information Theory 16(1), 41–46. doi:10.1109/TIT.1970.1054406', 'https://doi.org/10.1109/TIT.1970.1054406'),
'clark2019': ('Clark, C., Lee, K., Chang, M.-W., Kwiatkowski, T., Collins, M., Toutanova, K. (2019). BoolQ: Exploring the surprising difficulty of natural yes/no questions. NAACL 2019. arXiv:1905.10044.', 'https://arxiv.org/abs/1905.10044'),
'cobbe2021': ('Cobbe, K., Kosaraju, V., Bavarian, M., et al. (2021). Training verifiers to solve math word problems. arXiv:2110.14168.', 'https://arxiv.org/abs/2110.14168'),
'datacamp': ("Crabtree, M. (2026). Jev: TypeSafe's System One Model Explained. DataCamp blog, 16 September 2026. Secondary source; repeats vendor benchmark figures.", 'https://www.datacamp.com/blog/system-one-models-jev'),
'deepseek2025': ('DeepSeek-AI (2025). DeepSeek-R1: Incentivizing reasoning capability in LLMs via reinforcement learning. arXiv:2501.12948.', 'https://arxiv.org/abs/2501.12948'),
'dehghani': ('Dehghani, M., Gouws, S., Vinyals, O., et al. (2019). Universal Transformers. ICLR 2019. arXiv:1807.03819.', 'https://arxiv.org/abs/1807.03819'),
'dekoninck2024': ('Dekoninck, J., Baader, M., Vechev, M. (2024). A unified approach to routing and cascading for LLMs. arXiv:2410.10347.', 'https://arxiv.org/abs/2410.10347'),
'ding2024': ('Ding, D., Mallick, A., Wang, C., et al. (2024). Hybrid LLM: Cost-efficient and quality-aware query routing. ICLR 2024. arXiv:2404.14618.', 'https://arxiv.org/abs/2404.14618'),
'ding2025bestroute': ('Ding, D., Mallick, A., Zhang, S., et al. (2025). BEST-Route: Adaptive LLM routing with test-time optimal compute. arXiv:2506.22716.', 'https://arxiv.org/abs/2506.22716'),
'du2025cdr': ('Du, Y., Guo, C., Wang, W., et al. (2025). Cognitive decision routing in large language models: When to think fast, when to think slow. arXiv:2508.16636.', 'https://arxiv.org/abs/2508.16636'),
'evans2008': ('Evans, J.St.B.T. (2008). Dual-processing accounts of reasoning, judgment, and social cognition. Annual Review of Psychology 59, 255–278. doi:10.1146/annurev.psych.59.103006.093629', 'https://doi.org/10.1146/annurev.psych.59.103006.093629'),
'feng2024': ('Feng, T., Shen, Y., You, J. (2024). GraphRouter: A graph-based router for LLM selections. arXiv:2410.03834.', 'https://arxiv.org/abs/2410.03834'),
'feng2025ipr': ('Feng, A., Srinivasan, B., Zhou, Y., et al. (2025). IPR: Intelligent prompt routing with user-controlled quality-cost trade-offs. EMNLP 2025 Industry Track, pp. 2484–2498.', 'https://aclanthology.org/2025.emnlp-industry.170/'),
'geva2021': ('Geva, M., Khashabi, D., Segal, E., et al. (2021). Did Aristotle use a laptop? A question answering benchmark with implicit reasoning strategies. TACL 2021. arXiv:2101.02235.', 'https://arxiv.org/abs/2101.02235'),
'google': ("Vahdat, A., Dean, J. (2025). How much energy does Google's AI use? We did the math. Google Cloud Blog, 21 August 2025. Technical paper: Elsworth, C., Huang, K., Patterson, D., et al. (2025). Measuring the environmental impact of delivering AI at Google Scale. arXiv:2508.15734 (v1, submitted 21 August 2025).", 'https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference'),
'graves': ('Graves, A. (2016). Adaptive computation time for recurrent neural networks. arXiv:1603.08983.', 'https://arxiv.org/abs/1603.08983'),
'hai': ('Stanford HAI (2025). AI Index 2025: State of AI in 10 Charts. Stanford Institute for Human-Centered Artificial Intelligence, 7 April 2025.', 'https://hai.stanford.edu/news/ai-index-2025-state-of-ai-in-10-charts'),
'he2025selfroute': ('He, Y., Ding, X., Cai, B., et al. (2025). Self-Route: Automatic mode switching via capability estimation for efficient reasoning. arXiv:2505.20664.', 'https://arxiv.org/abs/2505.20664'),
'hu2024': ('Hu, Q.J., Bieker, J., Li, X., et al. (2024). RouterBench: A benchmark for multi-LLM routing system. arXiv:2403.12031.', 'https://arxiv.org/abs/2403.12031'),
'jevdocs': ('Jev API documentation, jev-ai.pro. Used for request format, authentication and usage rules only; no benchmark data.', 'https://jev-ai.pro/docs'),
'jitkrittum2023': ('Jitkrittum, W., Gupta, N., Menon, A.K., et al. (2023). When does confidence-based cascade deferral suffice? arXiv:2307.02764.', 'https://arxiv.org/abs/2307.02764'),
'joshi2017': ('Joshi, M., Choi, E., Weld, D.S., Zettlemoyer, L. (2017). TriviaQA: A large scale distantly supervised challenge dataset for reading comprehension. ACL 2017. arXiv:1705.03551.', 'https://arxiv.org/abs/1705.03551'),
'kahneman': ('Kahneman, D. (2011). Thinking, Fast and Slow. Farrar, Straus and Giroux.', None),
'kuhn2023': ('Kuhn, L., Gal, Y., Farquhar, S. (2023). Semantic uncertainty: Linguistic invariances for uncertainty estimation in natural language generation. ICLR 2023. arXiv:2302.09664.', 'https://arxiv.org/abs/2302.09664'),
'larson2019': ('Larson, S., Mahendran, A., Peper, J.J., et al. (2019). An evaluation dataset for intent classification and out-of-scope prediction. EMNLP-IJCNLP 2019, pp. 1311–1316.', 'https://aclanthology.org/D19-1131/'),
'li2025survey': ('Li, Z.-Z., Zhang, D., Zhang, M.-L., et al. (2025). From System 1 to System 2: A survey of reasoning large language models. arXiv:2502.17419.', 'https://arxiv.org/abs/2502.17419'),
'li2026llmrouterbench': ('Li, H., Zhang, Y., Guo, Z., et al. (2026). LLMRouterBench: A massive benchmark and unified framework for LLM routing. arXiv:2601.07206.', 'https://arxiv.org/abs/2601.07206'),
'lin2025speed': ('Lin, Z., Fu, Z., Chen, Z., et al. (2025). Controlling thinking speed in reasoning models. arXiv:2507.03704.', 'https://arxiv.org/abs/2507.03704'),
'madras2018': ('Madras, D., Pitassi, T., Zemel, R. (2018). Predict responsibly: Improving fairness and accuracy by learning to defer. NeurIPS 2018. arXiv:1711.06664.', 'https://arxiv.org/abs/1711.06664'),
'moslem2026': ('Moslem, Y., Kelleher, J.D. (2026). Dynamic model routing and cascading for efficient LLM inference: A survey. arXiv:2603.04445.', 'https://arxiv.org/abs/2603.04445'),
'mozannar2020': ('Mozannar, H., Sontag, D. (2020). Consistent estimators for learning to defer to an expert. ICML 2020. arXiv:2006.01862.', 'https://arxiv.org/abs/2006.01862'),
'muennighoff2025': ('Muennighoff, N., Yang, Z., Shi, W., et al. (2025). s1: Simple test-time scaling. arXiv:2501.19393.', 'https://arxiv.org/abs/2501.19393'),
'ong2024': ('Ong, I., Almahairi, A., Wu, V., et al. (2024). RouteLLM: Learning to route LLMs with preference data. ICLR 2025. arXiv:2406.18665.', 'https://arxiv.org/abs/2406.18665'),
'pan2025r2r': ('Pan, Z., Zhang, K., Zhao, Y., et al. (2025). Route to reason: Adaptive routing for LLM and reasoning strategy selection. arXiv:2505.19435.', 'https://arxiv.org/abs/2505.19435'),
'pu2025': ('Pu, X., Saxon, M., Hua, W., et al. (2025). ThoughtTerminator: Benchmarking, calibrating, and mitigating overthinking in reasoning models. arXiv:2504.13367.', 'https://arxiv.org/abs/2504.13367'),
'quach2023': ('Quach, V., Fisch, A., Schuster, T., et al. (2023). Conformal language modeling. arXiv:2306.10193.', 'https://arxiv.org/abs/2306.10193'),
'reuters': ('Reuters (2023). Focus: For tech giants, AI like Bing and Bard poses billion-dollar search problem. 22 February 2023.', 'https://www.reuters.com/technology/tech-giants-ai-like-bing-bard-poses-billion-dollar-search-problem-2023-02-22/'),
'silver': ('Silver, D., et al. (2016). Mastering the game of Go with deep neural networks and tree search. Nature 529, 484–489. doi:10.1038/nature16961', 'https://doi.org/10.1038/nature16961'),
'sloman': ('Sloman, S.A. (1996). The empirical case for two systems of reasoning. Psychological Bulletin 119(1), 3–22. doi:10.1037/0033-2909.119.1.3', 'https://doi.org/10.1037/0033-2909.119.1.3'),
'snell': ('Snell, C., Lee, J., Xu, K., et al. (2024). Scaling LLM test-time compute optimally can be more effective than scaling model parameters. arXiv:2408.03314.', 'https://arxiv.org/abs/2408.03314'),
'socher2013': ('Socher, R., Perelygin, A., Wu, J., et al. (2013). Recursive deep models for semantic compositionality over a sentiment treebank. EMNLP 2013, pp. 1631–1642.', 'https://aclanthology.org/D13-1170/'),
'srivastava': ('Srivastava, G., Hussain, A., Srinivasan, S., Wang, X. (2025). Do LLMs overthink basic math reasoning? Benchmarking the accuracy-efficiency tradeoff in language models. arXiv:2507.04023 (accepted to ACL 2026 Findings).', 'https://arxiv.org/abs/2507.04023'),
'stanovich': ('Stanovich, K.E., West, R.F. (2000). Individual differences in reasoning: Implications for the rationality debate? Behavioral and Brain Sciences 23(5), 645–665. doi:10.1017/S0140525X00003435', 'https://doi.org/10.1017/S0140525X00003435'),
'su2025': ('Su, J., Healey, J., Nakov, P., et al. (2025). Between underthinking and overthinking: An empirical study of reasoning length and correctness in LLMs. arXiv:2505.00127.', 'https://arxiv.org/abs/2505.00127'),
'trace2025': ("Zhang, X.F., Mohananey, A., Chronopoulou, A., et al. (2025). Do LLMs really need 10+ thoughts for 'Find the time 1000 days later'? Towards structural understanding of LLM overthinking. arXiv:2510.07880 (preprint).", 'https://arxiv.org/abs/2510.07880'),
'tu2025autothink': ('Tu, S., Lin, J., Zhang, Q., et al. (2025). Learning when to think: Shaping adaptive reasoning in R1-style models via multi-stage RL. NeurIPS 2025. arXiv:2505.10832.', 'https://arxiv.org/abs/2505.10832'),
'tversky': ('Tversky, A., Kahneman, D. (1974). Judgment under uncertainty: Heuristics and biases. Science 185(4157), 1124–1131. doi:10.1126/science.185.4157.1124', 'https://doi.org/10.1126/science.185.4157.1124'),
'typesafe': ('Almeida, D. (2026). Introducing System One Models & Jev. TypeSafe AI blog, 15 September 2026. Company source.', 'https://typesafe.ai/blog/introducing-system-one-models-and-jev'),
'wang': ('Wang, X., Wei, J., Schuurmans, D., et al. (2023). Self-consistency improves chain of thought reasoning in language models. ICLR 2023. arXiv:2203.11171.', 'https://arxiv.org/abs/2203.11171'),
'wason': ('Wason, P.C. (1966). Reasoning. In: Foss, B.M. (ed.) New Horizons in Psychology. Penguin Books.', None),
'wei': ('Wei, J., Wang, X., Schuurmans, D., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. NeurIPS 2022. arXiv:2201.11903.', 'https://arxiv.org/abs/2201.11903'),
'yang2026twin': ('Yang, P., Chen, W., Yang, T., et al. (2026). TwinRouterBench: Fast static and live dynamic evaluation for realistic agentic LLM routing. arXiv:2605.18859.', 'https://arxiv.org/abs/2605.18859'),
'yao': ('Yao, S., Yu, D., Zhao, J., et al. (2023). Tree of thoughts: Deliberate problem solving with large language models. NeurIPS 2023. arXiv:2305.10601.', 'https://arxiv.org/abs/2305.10601'),
'zhang2025alphaone': ('Zhang, J., Dong, R., Wang, H., et al. (2025). AlphaOne: Reasoning models thinking slow and fast at test time. arXiv:2505.24863.', 'https://arxiv.org/abs/2505.24863'),
'zhang2026evoroute': ('Zhang, G., Yu, H., Yang, K., et al. (2026). EvoRoute: Experience-driven self-routing LLM agent systems. arXiv:2601.02695.', 'https://arxiv.org/abs/2601.02695'),
'zhao2025difficulty': ('Zhao, B., Kapusuzoglu, B., Balasubramaniam, K., et al. (2025). Optimizing reasoning efficiency through prompt difficulty prediction. arXiv:2511.03808.', 'https://arxiv.org/abs/2511.03808'),
'zheng2025disrouter': ('Zheng, H., Xu, H., Lin, Y., et al. (2025). DiSRouter: Distributed self-routing for LLM selections. arXiv:2510.19208.', 'https://arxiv.org/abs/2510.19208'),
'zhou2023ifeval': ('Zhou, J., Lu, T., Mishra, S., et al. (2023). Instruction-following evaluation for large language models. arXiv:2311.07911.', 'https://arxiv.org/abs/2311.07911'),
'zhou2026': ('Zhou, S., Ling, R., Chen, J., et al. (2026). When more thinking hurts: Overthinking in LLM test-time compute scaling. arXiv:2604.10739.', 'https://arxiv.org/abs/2604.10739'),
}

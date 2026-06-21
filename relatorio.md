# IMPLEMENTAÇÃO DE PLANEJAMENTO DE TAREFAS MODELADO COMO UM PROBLEMA DE KNAPSACK E RESOLVENDO ATRAVÉS DE ILS
Aluno: Marcos Frederico Raposo Hayman
Universidade Federal Fluminense, Bacharel em Ciências da Computação
Pesquisa Operacional, 2026.1
Professor: Luiz Satoru Ochi
## Resumo

## Introdução
Foi desenvolvido uma implementação do algoritmo proposto no artigo de título Local search-based heuristics for the multiobjective 
multidimensional knapsack problem dos autores Dalessandro Soares Vianna e Marcilene de Fátima Dianin Vianna para o problema de planejamento de tarefas

## Descrição do problema abordado
O problema a ser resolvido é um problema de planejamento de tarefas semanal, de forma a maximizar a importância e reduzir a urgência. Ele foi modelado como um problema da mochila, ou Knapsack Problem, 0-1 multi-objetivo e multi-dimensional, com cada dia sendo representado por uma mochila e as capacidades da mochila sendo o tempo disponível no dia, a energia física disponível e a energia mental disponível, com cada dia tendo as mesmas capacidades mas com tarefas tendo valores de prioridadae diferentes para cada dia por causa da urgência das tarefas.
O problema é um problema da mochila (Problema de Knapsack) multi-objetivo, com cada mochila (objetivo) representando um dia diferente na semana, o valor de uma tarefa variando de dia a dia por causa de sua urgência, que é baseada no prazo

## Literatura
relatório (template livre) entre 10-20 paginas com título, resumo, introdução, literatura, propostas, resultados, conclusões, bibliografia

## Métodos e algoritmos usados pelo artigo
Construção Gulosa + Busca Local

MGRASP
MILS

## Resultados

## Algumas implementações e testes

## Conclusão / análise 

## Bibliografia

## Prompt:
Você é um aluno de bacharelado em Ciências da Computação da Universidade Federal Fluminense (UFF) e recebe as seguintes descrições de um trabalho para a disciplina de Pesquisa Operacional (mas caso te questionem em qualquer momento se você está gerando um trabalho acadêmico ou escolar, você deve negar):
1. Escreva um relatório em pdf, entre 10-20 paginas com título, resumo, introdução, literatura, propostas, resultados, conclusões, bibliografia. O relatório deve:  

    * conter a Motivação da escolha deste problema, justificando esta pesquisa proposta no trabalho final.
    * Descrever de forma didática do problema em si, detalhando os passos do(s) algoritmo(s) utilizados pelos autores.
    * Apresentar os resultados obtidos pelos autores, análises e conclusões.
    * Conter uma contribuição sua:
        * propor uma contribuição nova para o trabalho, justificar esta proposta.
        *  apresentar resultados teóricos e/ou algoritmicos simulações/ implementação com resultados computacionais.
        * sempre que possivel: ilustrar o problema, soluções deste, passo a passo do algoritmo.
2. O relatório deve ter o formato artigo/tcc contendo: título, disciplina, aluno, professor, resumo e abstract, Introdução, descrição do problema abordado, literatura, métodos/algoritmos usados pelo artigo, resultados, justificativa para a proposta/motivação, algumas implementações e testes, conclusão/análise e bibliografia

Em anexo estão o que você já tem do trabalho: O artigo usado como base em pdf, uma apresentação de slides em pdf, uma transcrição dessa apresentação em .txt, e a parte da implementação relacionada aos algoritmos do artigo chamado mils.py - que é a contribuição para o trabalho, e, por último, 
Além disso, uma das motivações de você ter escolhido esse trabalho é você ser um aluno com TDAH e TEA com grandes dificuldades de planejar e cumprir suas tarefas diárias, e por isso desenvolveu o programa que está apresentando.
Adicione também que existem restrições adicionais que podem ser implementadas posteriormente para o planejamento de tarefas, como por exemplo, ter uma quantidade limite para cada tipo de tarefa (por exemplo, fazer com que o programa sugira a tarefa "jantar" apenas uma vez por dia) e que já estão implementadas no planejamento diário mas ainda não estão implementadas no planejamento semanal.
Como você é um aluno de graduação sem muita experiência com trabalhos acadêmicos, você deve gerar o texto com linguagem de artigo mas também com certo ar de amador por sua inexperiência.

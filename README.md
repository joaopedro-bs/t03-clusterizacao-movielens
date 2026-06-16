# T03 — Clusterização com MovieLens 1M
**Disciplina:** CPS833 — Data Mining · PESC/COPPE-UFRJ  
**Professor:** Geraldo Zimbrão  
**Aluno:** Joao Pedro Barbosa  

---

## Objetivo

Aplicar técnicas de clusterização sobre o MovieLens 1M, identificando grupos significativos de filmes a partir dos padrões de avaliação dos usuários. O trabalho compara diferentes algoritmos de agrupamento, estuda o efeito da variação do número de clusters, analisa outliers, aplica redução de dimensionalidade e interpreta os agrupamentos semanticamente.

## Dataset

- **Fonte:** https://files.grouplens.org/datasets/movielens/
- **~1 milhão** de avaliações · **~6 mil** usuários · **~4 mil** filmes
- Notas de 1 a 5; cada usuário avaliou ao menos 20 filmes
- Arquivos usados: `ratings.dat` e `movies.dat` (separador `::`)

## Entregáveis

- [ ] `main.ipynb` — notebook único executado end-to-end, todas as saídas visíveis
- [ ] `main.html` — exportado via `nbconvert`
- [ ] Gráficos e tabelas comparativas embutidos no notebook
- [ ] Conclusão final no notebook

## Como reproduzir

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar e exportar
jupyter nbconvert --to notebook --execute main.ipynb --output main.ipynb
jupyter nbconvert --to html main.ipynb --output main.html
```

> Os dados são baixados automaticamente pelas células de download no notebook.  
> Para usar cópia local, coloque os arquivos em `data/raw/ml-1m/`.

## Estrutura

```
t03_clusterizacao-movielens/
├── data/
│   ├── raw/          # dados originais (não versionados)
│   └── processed/    # matrizes e representações intermediárias
├── figures/          # gráficos salvos em PDF/PNG
├── results/          # artefatos de saída
├── src/              # funções utilitárias
├── main.ipynb
├── main.html
├── requirements.txt
├── README.md
└── CLAUDE.md
```

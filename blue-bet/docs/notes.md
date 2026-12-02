BLUE BET
Play Outsider à domicile ? 

Ask LLM to map nation to country 

** Why "G" extracted in nation ?
------------------------------

* Download Tableau public

***** Build Dashboard V2 :
- Reduce left pane size (flag, country, top 11, top 23)
and content size

- Add Fifa scores

- Add interactive table with groups (A to L) : 
highlight 4 teams in top 11,23 + Fifa ranking when selected

- Theme : Fond Gris, Contenu vert  bleu

* Share tableau on cloud


------------------------------

create features : 


- Is_ovr_winner ( Is_ovr_home_winner, Is_ovr_away_winner)


- Améliorer OosH et OosA (penalize low odds)
F = linreg(G)
Note positively points above F 
For x (points) in G (Yg > Y,f) : 
Score = Odd_opportunity_score_Home = OosH
∆y = Yg - Yf ; ∆x = Xg - Xf 
OosH = √(∆x² + ∆y²

same for away

----------

clean_player.py

- Why is G extracted from 
'Khvicha Kvaratskhelia (born 12 February 2001) is a footballer from Georgia (country)\u200e who plays...'


- import mapping from gouvernane
------------------

Att_3, Mid_3, Def_4, G_1,
mapping position:zone 
cb:def, cm:mid, rw:att
-------------------
LEAKAGE / TO PREDICT features : (to analyse, never in a model df (except as a target)
Cleansheet_Home, Cleansheet_Away
Is_Home, Is_Away, Is_Draw
Is_H2_Win, 
Home_Goal , Away_Goal

--------------- STRUCTURE

Define output location of documents and dataframes in the .py scripts

--------------DATA
- Add FIFA score
-----------------

POWER BI 

World cup 2022 ? (type/nb of result comparable because same competition
World cup 2026 : qualifs

International teams : Players value

Combine ?
----------------------
FUTURE

- Add ELO score post 2020*

----------------------


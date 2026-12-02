import seaborn as sns
import matplotlib.pyplot as plt
from scripts.config import WC_PLAYER_FE
from scripts.utils.io import read_df


df_wcp = read_df(WC_PLAYER_FE)

sns.set_theme(style="whitegrid")

fig1, axes1 = plt.subplots(1, 2, figsize=(16, 6))

sns.scatterplot(data=df_wcp, x="Home_Odd_Mean", y="d_ovr_11_home", alpha=0.7, ax=axes1[0], color="blue")
axes1[0].set_title("Home: Mean Odds vs. Rating Difference (Full)")
axes1[0].set_xlabel("Home_Odd_Mean")
axes1[0].set_ylabel("d_ovr_11_home (Home - Away)")

sns.scatterplot(data=df_wcp, x="Away_Odd_Mean", y="d_ovr_11_away", alpha=0.7, ax=axes1[1], color="orange")
axes1[1].set_title("Away: Mean Odds vs. Rating Difference (Full)")
axes1[1].set_xlabel("Away_Odd_Mean")
axes1[1].set_ylabel("d_ovr_11_away (Away - Home)")

plt.tight_layout()
plt.show()

fig2, axes2 = plt.subplots(1, 2, figsize=(16, 6))

sns.scatterplot(data=df_wcp, x="Home_Odd_Mean", y="d_ovr_11_home", alpha=0.7, ax=axes2[0], color="blue")
axes2[0].set_xlim(1, 10)
axes2[0].set_ylim(-10, 15)
axes2[0].set_title("Home: Mean Odds vs. Rating Difference (Zoomed 1-3)")
axes2[0].set_xlabel("Home_Odd_Mean (Zoomed)")
axes2[0].set_ylabel("d_ovr_11_home (Home - Away)")

sns.scatterplot(data=df_wcp, x="Away_Odd_Mean", y="d_ovr_11_away", alpha=0.7, ax=axes2[1], color="orange")
axes2[1].set_xlim(1, 3)
axes2[1].set_title("Away: Mean Odds vs. Rating Difference (Zoomed 1-3)")
axes2[1].set_xlabel("Away_Odd_Mean (Zoomed)")
axes2[1].set_ylabel("d_ovr_11_away (Away - Home)")

plt.tight_layout()
plt.show()

# 同じデータでも問いに合わせて図を変える

![模擬データで比較する6種類の図](../assets/field-examples/plot-gallery.png)

上の3図は**同じ12人分の模擬反応時間**を使う。各条件80試行で、条件間で対応するのは参加者だけ。下の3図は別々の神経活動の模擬例であり、一つの実験の結果として結び付けない。

| 図 | 読み方 | 見落としやすい点 |
|---|---|---|
| a 対応のある点と線 | 一人ずつ条件別の中央値を結ぶ。12人のうち10人で手がかりがあると短い | 中央値だけでは遅い試行の変化が残らない |
| b 経験累積分布 | 横軸の時刻までに反応した試行の割合を読む。条件ごとに960試行をまとめた曲線が途中で交差する | 一人の試行が多いとその人の寄与も大きい。960人の独立標本として検定しない |
| c 分位点ごとの差 | 各参加者の同じ分位点で「あり − なし」を求める。薄線は個人、太線は差の中央値。第50百分位で −23.75 ms、第90百分位で +30.5 ms | 同じ順位の反応時間を比べている。個々の試行を対にした差でも、全員分をまとめた分布の差でもない |
| d スパイクラスタ | 1行が1試行、縦の短線が1発。刺激開始の破線に対して発火が集まる時刻と試行間のばらつきを読む | 試行順を変えたら基準を明記する。発火率を読むにはビン幅と分母も必要 |
| e ヒートマップ | 1行が1ユニット。明るい部分が右下へ移るのは、模擬データのピーク時刻順に並べたため | 表示順で作った傾きを伝播の証拠にしない。順序の決定と評価に同じ測定値を使った場合は明記する |
| f 極座標で示す方向選択性 | 方向が周期的で、0°と360°が同じ向きを指す。半径は各方向10秒間の発火数を秒数で割った値 | 角度順に結んだ線は補助線。面積で比較しない。正確な条件差を読むときは直交座標へ展開する |

## この図の英文キャプション

**Simulated responses across trials and units.** a, Lines join median response times for the same participant across cue conditions (12 participants, 80 trials per condition per participant). b, Empirical cumulative distributions across 960 trials per condition. c, Within-participant percentile differences (cue minus no cue). Thin lines show individual participants and the dark line shows the median difference at each percentile. d, Spike times of one unit across 40 trials. e, Activity of 30 units ordered by simulated peak latency. Vertical dashed lines in d and e mark stimulus onset. f, Mean firing rate at 12 directions with 10 s of exposure each. Panels d–f use independent simulations.

## 再生成と確認

スキルのルートで `python3 scripts/figure_gallery.py build` を実行する。NumPyとMatplotlibを使う。指定先に論文幅183 mmのPDF、PNG、a〜cの個別SVG、条件別の反応時間CSVが作成される。保存先は新しいフォルダを指定する。CSVの `cue` は0が手がかりなし、1があり。試行番号は条件内の通し番号である。

実データでは主張に必要な図だけを選ぶ。たとえば参加者ごとの一貫性を問うならa、遅い反応で差の向きが変わるかを問うならcを軸にする。a〜fを毎回並べる必要はない。ほかの測定と候補は[図種の対応表](design-decisions.md)を参照する。

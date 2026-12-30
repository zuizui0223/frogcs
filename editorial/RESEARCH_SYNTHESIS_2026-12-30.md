# 研究原稿の統合に向けた確認記録（2026-12-30）

この記録は研究資料の参照・統合用であり、投稿先を指定するものではない。既存の原稿・コード・結果は変更しない。

## 採用する研究の主線

1. North American Amphibian Monitoring Program の発声記録（4,248地点、63,180訪問）は、捕食者適合度と冠水植生にかかわる地理的な関連を示す。成体発声は繁殖成功の直接指標ではない。
2. 同じモデル構造・率条件において、植生の二つの機能（有尾類からの逃避、ヤゴの採餌支援）を操作すると、観測と同方向の4符号が増える一方で、水生カエルコホート量は減少しうる。
3. 捕食者と獲物の相対的な発育時期によって、二機能の正味の人口学的効果が逆転しうる。自然湿地での機構・逆転の直接実証は今後の課題。

## 最新の広域解析と原稿（PR #192）

- Uniform 背景、maxnet/ENMeval、LQ、RM 1–5、4空間ブロックの平均検証CBIで選択する仕様。異なるSDM仕様を比較した後に選択した仕様であることは透明にする。
- 主解析の係数と95%点別路線ブートストラップ区間（既存出力から丸め）：
  
| 交互作用 | 推定値 | 95%区間 |
|---|---:|---:|
| O×S | −0.216 | [−0.286, −0.146] |
| O×V | −0.085 | [−0.121, −0.046] |
| S×V | +0.053 | [+0.003, +0.101] |
| O×S×V | +0.051 | [+0.013, +0.089] |

- S×V minus O×V = +0.138 [0.072, 0.200]。水域・湿地・気候を加えても4方向は同じだが、調整三者交互作用の区間は0を含む。別背景と路線内は感度分析として保持する。Target-groupではO×Sのみ個別区間が0を外れる。4方向の整合と4つの有意性を区別する。
- この更新はシミュレーションの4符号目標を変えない。既存の独立2組×256構造、27率条件の結果、および到着×水生期間の比較を主結果として維持する。
- 出典：[PR #192](https://github.com/zuizui0223/frogcs/pull/192)、[再解析の記録](../research/results/enmeval_lq_cbi_20261228/README.md)。

## 加入時期に関する探索（PR #193・#194）

繁殖場所・繁殖構造という別の生物学的軸に研究を広げる可能性はあるが、現在の原稿の核心をこれらの結果に置き換えない。

- #193：408種の探索から得た加入時期情報は限定的。単一時点の加入を仮定したモデルでの閾値は自然集団の加入日を意味しない。
- #194：厳密な文献監査では穴内産卵186ラベルについて産卵から水中加入までの期間を確認できた種は0。葉巣3種の確かめられた時間範囲があるが、飼育条件・種差との交絡を残す。分散加入と構造・種の不確実性を考慮すると、逆転は条件依存的で、152行の比較で対向する95%区間がともに0を外れたものは0。これは繁殖構造間の一般的な逆転の証拠ではない。
- 参考：[PR #193](https://github.com/zuizui0223/frogcs/pull/193)、[PR #194](https://github.com/zuizui0223/frogcs/pull/194)。探索過程と負の結果は保持する。

## 考察を強める一次実験（本文候補）

Willink et al. (2014), *Evolutionary Ecology* 28:103–116, DOI [10.1007/s10682-013-9661-z](https://doi.org/10.1007/s10682-013-9661-z), Results / Fig. 4–5:
- 水中に入ってから等しい24時間の曝露で、早期孵化個体の死亡率はヤンマ科で16.3パーセントポイント低かった（95% CI 10.8–21.9）、コオイムシ科で7.1ポイント高かった（3.3–11.0）。トンボ科では孵化齢の効果が検出されなかった。
- 発生7日目という共通終点では、水中曝露が2日長い早期孵化個体の生存率が3捕食者すべてで低かった（安全な卵期を前提とした実験）。
- この区別は、捕食者の種類、発育段階、曝露時間を区別すべき理由を与える。冠水植生の二機能、サンショウウオ幼生の攻撃率、自然条件の反転閾値の直接検証ではない。

Proposed discussion wording (not incorporated in the manuscript):
> In red-eyed treefrogs, the effect of hatching age on mortality during equal 24-h aquatic exposure differed among insect predators: early hatchlings experienced lower mortality with aeshnids but higher mortality with belostomatids. At a common developmental age, however, longer aquatic exposure was detrimental across all three predator types tested (Willink et al., 2014). This distinction motivates separating developmental vulnerability from the duration of predator overlap. Our model asks whether the resulting balance between two habitat-mediated pathways can reverse the net cohort response.

## 原稿整合の次工程

- PR #192 の原稿・図1・補足資料を統合の基準にし、上記の一次実験は考察で使う候補とする。文献登録・引用本文・図・補足の記述を一緒に更新する。
- 旧Word生成スクリプト `submission/ecology_letters_20261108/build_cd_author_review.py` は、旧Abstractの文言、登録文献数、旧図1のハッシュ、タイトルページの語数を固定検証している。新稿ではそれらを再検証・更新する必要がある。旧Wordを最新稿として流用しない。
- 原稿の統合前に、数値・図・文献とその原本の照合を行い、最新の生成物を再確認する。本記録ではWord再生成や科学的再解析は行っていない。

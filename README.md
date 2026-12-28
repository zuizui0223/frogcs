# frogcs — カエルの発声・植生・三者関係

現在の研究は、北米4,248地点の発声パターンのマクロ解析と、カエル・ヤゴ・有尾類の機構シミュレーションを組み合わせるものです。

## Ecology Letters 統合稿（共著者確認用・未投稿）

**Relative developmental timing can reverse the demographic effects of habitat-mediated predation**

投稿順は Ecology Letters（Letter）→ The American Naturalist（Major Article、ELで不採択の場合のみ）。[投稿方針と切替条件](submission/ecology_letters_20261108/SUBMISSION_ROUTE_20261202.md)。著者承認、利用許諾、研究専用DOIと査読アクセスは未確定。

- [統合稿本文と図の説明](editorial/MAIN_TEXT_CD_ECOLOGY_LETTERS_2026-11-09.md)
- [補足資料](editorial/SUPPLEMENTARY_METHODS_AND_EVIDENCE_R1_R4_2026-11-05.md)
- [タイトルページ](submission/ecology_letters_20261108/TITLE_PAGE_CD_AUTHOR_REVIEW.md)と[共著者の確認事項](submission/ecology_letters_20261108/COAUTHOR_REVIEW_AND_SUBMISSION_APPROVAL_REQUEST.md)
- [データ・コードの出典、寄託準備、査読者アクセスの確認事項](submission/ecology_letters_20261108/DATA_CODE_DOI_ARCHIVE_PREFLIGHT_20261109.md)

本文のファイル名は作成日の11月9日を保持している。11月28日の整合版に、広域の鳴き声解析と食物網モデルの関係を明確にする原稿編集を加えた。モデルでは野外と同じ向きの関連が生じても、植生がカエルの個体群に利益をもたらすとは限らず、損得は捕食者と獲物の相対的な発育時期で変わる。

主解析の捕食者適合度はENMeval（MaxEnt/maxnet、LQ固定、RM 1〜5、空間4分割の平均検証CBI最大）で推定する方式に更新した（[選択・再解析・再現コード](research/results/enmeval_lq_cbi_20261228/README.md)、[主図1](editorial/figures/Figure1_Primary_Acoustic_Interactions.png)）。捕食者の適合度を冠水植生を使わずに推定すると、広域解析の4つの交互作用の符号は、背景地点の選び方を変えても一致した。均一に背景地点を選んだ場合には4つの95%区間がすべてゼロを外れた。同じ捕食者群の他種の記録地点を背景とした場合には、トンボと有尾類の適合度の交互作用だけがゼロを外れた。群間の冠水植生交互作用の差は両背景で正となった。気候・開放水面・湿地面積を共変量に加えた場合も4方向は維持したが、別背景での群間差の区間は0を含む。モデルの4符号目標およびシミュレーション結果は変更しない。従来のロジスティック解析・年別土地被覆・野外予測は過去の感度分析として区別した。翌季への持ち越しの解析は補足資料に収録した。

## 過去の稿と解析結果

- [11月5日の統合稿（当時の数値監査の参照先）](editorial/MAIN_TEXT_R1_R4_SUBMISSION_CANDIDATE_2026-11-05.md)
- [G18：独立USGSの発声・幼生同一調査の肯定的関連と、後年予測の未達](research/G18_USGS_INDEPENDENT_CALL_LARVA_OBSERVATION_VERIFIED_RESULT_2026-11-08.md)
- [G17b：元G15の保存済み予測を対角に固定し、O/S適合度順位の影響を分離](research/G17B_EXACT_G15_ANCHORED_CROSSSWAP_VERIFIED_RESULT_2026-11-08.md)
- [G17：元G15対角の固定数値再現基準が不合格だった記録](research/G17_FAILED_ORIGINAL_DIAGONAL_NUMERICAL_REPLAY_2026-11-08.md)
- [G16：ABC野外予測の背景依存性を56地理ブロック・V0/V1・SDM順位まで分解](research/G16_SDM_BACKGROUND_REVERSAL_VERIFIED_RESULT_2026-11-08.md)
- [G15：ABC選別794提案と199率×発育条件帰無での野外予測背景依存性](research/G15_ABC_ACOUSTIC_SELECTION_SPECIFICITY_VERIFIED_RESULT_2026-11-07.md)
- [G14：元のABC794採択モデルと北米4,248地点の地理的発声予測を接続](research/G14_ABC_POM_FIELD_ACOUSTIC_ENSEMBLE_VERIFIED_RESULT_2026-11-07.md)
- [G13：ABC型POMで率・発育条件を調整しても残る食物網構造の識別力](research/G13_ABC_POM_CONDITIONAL_STRUCTURE_NULL_VERIFIED_RESULT_2026-11-07.md)
- [G12：ABC型POM 20,000提案のprior感度・647機構の識別可能性](research/G12_ABC_POM_PRIOR_IDENTIFIABILITY_VERIFIED_RESULT_2026-11-07.md)
- [G11：旧256構造と重複しない新256構造で再現した肯定結果](research/G11_DISJOINT_STRUCTURE_HOLDOUT_VERIFIED_RESULT_2026-11-07.md)
- [G10：率×発育条件で補正した4符号生成と人口学的帰結の検証](research/G10_RATE_CONTEXT_STANDARDIZED_G9_VERIFIED_RESULT_2026-11-07.md)
- [G9：新規4符号生成782組×カエル量帰結の完全対応表](research/G9_COMPATIBILITY_DEMOGRAPHY_JOINT_RESULT_2026-11-07.md)
- [G8：256構造×27率条件の全結果と一般化の限界](research/G8_27RATE_VERIFIED_RESULT_2026-11-07.md)
- [G8全27率の図と監査済み数値](research/results/g8_27rate_paired_20261107/audited/G8_27rate_pattern_vs_population.png)
- [P1：植生がカエルに有利になる条件と反転の内訳](research/P1_VEGETATION_BENEFIT_RESULT_2026-11-06.md)
- [補足Methods・全結果・推論の範囲](editorial/SUPPLEMENTARY_METHODS_AND_EVIDENCE_R1_R4_2026-11-05.md)
- [一次文献とデータ・コードの由来](editorial/DATA_CODE_AND_REFERENCE_PROVENANCE_2026-11-06.md)
- [コード・データ・再現手順の入口](research/README.md)

**独立したUSGS野外データG18では、同じサンプルの発声と幼生検出に正の関連がありました（発声あり45/860、なし125/12,842）。しかし、先行発声を加えても後日の幼生検出の地点外予測改善は不確実で、2015〜2016年への予測は悪化しました。** 幼生生残・実測捕食圧・野外ABC事後機構の同定には至っていません。

11月5日稿の主結果は、**理想化した広域の相互作用符号を生成できても、カエル個体群に利益をもたらすとは限らず、その損得は発育条件で逆転する**ことです。同一256食物網構造のモデル内で、加入時期と水中期間を独立に操作しました。植生の二機能を両方ONにする効果は、遅い加入・短い水中期間で平均logカエル量 −0.1864、早い加入・長い水中期間で +0.1163 でした。早期加入が不利益をほぼ解消し、長い水中期間が加わると利益になります。[P1の全4条件と区間](research/P1_PURE_ARRIVAL_DURATION_TRUE80_VERIFIED_RESULT_2026-11-05.md)を保持しています。

独立256構造を用いた植生機能の比較では、歴史的に選んだ仮想率で4符号成立率が **3.52%から14.06%** へ増えました。**G8で27の率条件すべてを対応比較した結果、全条件平均の符号成立率は +2.705ポイント［+2.021,+3.410］、平均logカエル量は −0.04030［−0.04918,−0.03109］**。固定率の正の非加法性は全率条件に一般化せず、発育条件2ではカエル量への効果が正へ変わりました（+0.02521［+0.01507,+0.03543］）。全64分割・66ジョブと既存44数値の原稿QAは成功。**G9では新しく4符号を生成した782組のうち571組（73.0%）でカエル量が減少**しました。ただし**G10で率×発育条件を揃えると、非生成群への超過減少は認められず、差は−4.93ポイント［−11.28,+0.83］**でした。関係の方向は発育条件で逆転します。いずれも合成モデル内の結果であり、実測捕食率や野外因果の証明ではありません。

**ABC型POMの追加監査G12では、元の794/20,000提案が647構造に分散し、仮想率priorの再重み付けで4符号採択率が1.09〜6.85%へ変わりました。** 採択機構は自然の事後確率でなく、モデル内の候補です。G11では別の256構造において4符号生成増加とカエル量低下の両方向が再現されました。

**G13の条件付き帰無では、4符号に適合する647モデルIDは、元81率×発育条件だけで採択が決まる場合の平均712より少なく（p=0.0002）、構造の選別情報が残りました。** 一方、647種類の候補が残り、自然湿地の機構や野外ABC事後確率は特定できません。

**G14では、ABCで採択した794提案の平均応答形を地理的に分離した野外データへ適用し、uniform背景でだけ環境モデルへの追加予測改善が得られました（NLL改善+0.001155［+0.000253,+0.002427］）。target-group背景と自由な4交互作用モデルに対する頑健な優位性は確認できず、事前固定した両背景ゲートは不合格です。**

**G15でABC選別の独自性をさらに検証すると、同じNAAMP地点に対して199条件付き帰無モデルすべてに勝つのはuniform背景だけで、target-group背景では199モデルすべてに負けました。4符号だけの固定対照には両背景で勝ちましたが、独立した野外機構同定には至りません。**

**G16では、G15の全1,707,696地点予測を原本から再照合し、SDM背景間のABC−帰無利益の差の95.6%が景観冠水植生なしの3,742地点に由来することを確認しました。全56地理ブロックの一つずつの除外でも逆転方向は維持され、O/S適合度順位は背景間で完全には一致しません。これは結果の由来の診断であって、野外の捕食機構を実証するものではありません。**

**G17bでは、G17の数値再現ゲート不合格を保持したうえで、元G15の保存済み対角予測を使う別の事後的検証により、ABCの帰無モデルに対する勝敗は環境モデルよりO/S適合度の順位入力に依存することを確認しました。** 元G17は不合格のままで、野外捕食機構を同定したとは扱いません。

野外とのG4–G7比較では機構を選べる確かな予測改善には届いておらず、[G7の結果・固定仕様・不確実性](research/G7_TRAIT_COMPOSITION_RESULT_2026-11-06.md)も保持しています。鳴き声は繁殖成功、適合度は捕食者密度、景観植生は池内の隠れ場の直接測定ではありません。

## 過去の内容

旧稿・途中段階の機構解釈・完了した旧計画は[legacy](legacy/README.md)へ整理しました。最新の結論と混ぜて読まないでください。全結果と失敗例は保持しています。

旧RC6論文の`paper/`、`submission/`、`revision/`、`provenance/`および再現コードは凍結された別の科学パッケージです。現在の投稿原稿ではありません。検証・CI・原資料の参照先として使われているため、この整理では物理パスを維持しました。[旧READMEの原本](legacy/frozen_navigation_20261026/README.md)は履歴資料として保存しています。

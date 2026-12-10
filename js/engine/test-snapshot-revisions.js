// Reviewed revisions retain the same paper, scored part, mark tariff and scheme.
// Require the exact old and revised fingerprints so future unreviewed changes
// cannot inherit these exceptions.
export const testSnapshotRevisions = {
  // OCR J203 November 2021 Paper 1: restore the shared stimulus and exact question crops.
  OCR_J203_2021_NOVEMBER_01_Q16_P01: {"before":"3a4a742239738256d89933ad59456a724cacc7e186c98d975e16995aa8107ac7","after":"93f675d250c84eee1e95f4f7b78f84b05a480776d2f590ee701b328dcc87dd9e","compatibleCrops":["ec7a91e941c68110a0e27e47f3af1657ae51ae0ab986f44126491c913b67071a","a23c8c473d701562ecc1b261c8aa8c306060319cd6e9e8717e31a0fcff9928d3"]},
  OCR_J203_2021_NOVEMBER_01_Q17_P01: {"before":"8c3a508382b26cc566e15bb723867987af722ec60f30ee36ee8f9e6671663eab","after":"23e59b76d109fdfa59cd95ad02b3585d80c610491579fbe08d3453dcc62c94dc","compatibleCrops":["a45659d0b44231ca1d5e7125b55d5a9c0cb683db5ffaceb83a4458724804dc24","a4bbd826f4b69f1e0f447cafdf9ee6843b05bd314d9c8165e34b170585569c56"]},
  OCR_J203_2021_NOVEMBER_01_Q18_P01: {"before":"1a9bffe3ce1e3121c56398419a66472de76f8beed18324ac8cffdcaebc65f81f","after":"4febafd5798f47ae34f6076458a66cfbe73cdb25e023a0089c0528511754f78d","compatibleCrops":["1dde852c6aa384c3ca8c80d56e1a4946109a49bc46f969089f20db53fcbe00d0","29fa2914baf34c2bfe9635fbea7b86cf87424b3b7934fe32cfc5585127058649"]},
  OCR_J203_2021_NOVEMBER_01_Q19_P01: {"before":"3b7883611c0fd45876f4580d7aa592b50e489e1cd752ce01b2702412d1112069","after":"f92c82dcc3627193e845570d8602374f91182cc8d3d96425425d047d1da4788d","compatibleCrops":["05db57eb770dd693fe41dc73b844b0704f7bcd8d2c2151f9e62fb10d96dcff67","03da7f57b09ca6ba91743fc2e4812895200ee1995f921333e85662e9882ce0ce"]},
  OCR_J203_2021_NOVEMBER_01_Q20_P01: {"before":"8374b62f226c305bdcfc5ad63bccbd91f131629b9aef872275c833c6dcc6d248","after":"70e88576ee973775fd6a9f9bf15a4fa20b2c0a7d441bdc9d4644f3fb9e837398","compatibleCrops":["4d8e8c5fc45953777ffc6af3953a3061c3ab059b319fc16ef34b3b61a136e62b","cace7dbc6b338cd6c5c4e634a86b9b8eec789e1bee0318f59b2c7c046dadc90b"]},
  OCR_J203_2021_NOVEMBER_01_Q21_P01: {"before":"3a7454341310602cce6e3639d8b937f3bfda0966d3ce0176682f55e2a0578ec8","after":"cfd88c73eb6dd27580df94c3d8a9131171175088bcb510b7e77d4287ee3e6c11","compatibleCrops":["88620523d51bcb251e3a8e4d1c0dd6693c83eaaa869867cdaf84254b61d26b0a","5b113fbb959b6d01f45d20a2328607061e0e49d337a0499ad4fc11198107e956"]},
  OCR_J203_2021_NOVEMBER_01_Q22_P01: {"before":"6891bc5a51564cd138796e3e7ea1b59d753b1d25bab36c4da5b240d67b92d4a7","after":"56b8fad925889e120fb2292839fcf5d952abd04309bd8e5938f8522f8513b59a","compatibleCrops":["db10600a6ed26953486e81519fe31f6f81b42c4580e5d5c3964873970c30345f","7d51abe8d24752ca2f36c218b98d98b1bc72f35889fb855109d776c07a70e92b"]},
  OCR_J203_2021_NOVEMBER_01_Q23_P01: {"before":"00f6d85ad1607dda5a3416fc1333ad925175f7146c661e436df7bcf3c5bdd203","after":"a106794d3050f3d9aac4746257c958d23078eec59e91f64d76f10e03d989b482","compatibleCrops":["27630ea074a646d6a4779513ec51763fb76dc98216edb1d0f0e034197f6ea823","d131c1ff6260f73f01f69aac7fde0d87446e3adc346ebfc741216f728ab5e96e"]},
  // Synergy 8465 June 2025: remove the next printed part from four prompt crops.
  AQA_8465_2025_JUNE_4F_Q02_1: {"before":"307d4da568d0bfee6aafc6de65274426fc794c6adb6dc37942ed4960693295c5","after":"07b072914806684e34553ff1c20554e68f06cf9a038ef53e3c00679a711e61cc","compatibleCrops":["97586cf41b774803a2072350adb78a0851ee5abdcb548db831513136c1c35c0f","0ea75df3b52972016687671e7423dcd632617d3677f4bf6f4921fe750d899be1"]},
  AQA_8465_2025_JUNE_4F_Q03_4: {"before":"b7f00b40b737396e838d298da748c3a651ff1e7b633378535d19bd536ac03a75","after":"ce8ddee6e68d99008873512302b32b4afe68dce58e0a7bb224f30808ca86b894","compatibleCrops":["cf57387576ca86da5274b3bed0b9a31852d27bde6615f3730aca268531a256a5","8a49a1acd39f829fe461899c95a35158ebe50ae1cb053009c439e95fe868246e"]},
  AQA_8465_2025_JUNE_4F_Q07_4: {"before":"e00478b0ca11072bd19e0a5d4ff6a633aed0afbbcb83bff2614f9ed3c4a9947f","after":"cce0804b5d58aee5149440d274b640918a1bf5942d077f5bd9809555efeaf389","compatibleCrops":["5c1635377d7f7312158ea6f47dbee65dd45cb3e312860ea87398c06f75ad8bbf","06458710f3bb4acd4c5494503b02cbf72760d8ed8e413cf86044abfc1d56c6b4"]},
  AQA_8465_2025_JUNE_4H_Q04_2: {"before":"4cdbb3fda63f3baa947dce7902bda31460fe59d9107e1be26b656e876f10dfd2","after":"999415b6b6006c8d8b11332121fadbd3febe08c32c0cf8ae2ed37247457f6f99","compatibleCrops":["d7fb6239079c6f10b49fccfb8056d4417590d5c54f8444062e792a72ebfa9401","527f76f936ae7a3a00ca4968fbe68e4cbffc26eed72893591d9eb41224fb8933"]},
  EDX_9MA0_2020_OCTOBER_01_Q11_U02: {
    before: 'a16dbf51f40cd156a755d4d72a8aa8de9c6abc101c20d0313f90261394d8bad8',
    after: '536a114372c493f4db55c4cd53b30424c61d3c7a074f137b30558a57329965ca',
    promptRevised: true,
  },
  EDX_9MA0_2022_JUNE_32_Q04_U03: {
    before: 'c35045115bb6b740437a1819026cccbe9ec6329fff2498db572aa550fb50f1d8',
    after: '06749271fc577ca60f43566db44bd83b60cfe6c7b80c1d6575eeee156b90bced',
    promptRevised: false,
  },
  EDX_9MA0_2022_JUNE_32_Q04_U04: {
    before: 'e1c1e49692f8a8923fe9dabbb1ebe6709fd550fcea786830545aae527d19022a',
    after: '15ac62e317cea6722f7280f4603f931a45f202213930361cbff193fb6e253d9e',
    promptRevised: false,
  },
  EDX_8MA0_2025_JUNE_01_Q01_U01: {
    before: '86a47ff9b976e2f3bef55739b909075cb01765e0b48ecdafe10b08082a5ef193',
    after: 'a6bcf25049bf10ff2b65093d91392ddba849b2f8f2c5de32f3f3229284610ded',
    promptRevised: true,
  },
  EDX_8MA0_2025_JUNE_01_Q01_U02: {
    before: '5736556753307fbc4a6c7dc429c7ca134b5724db41c1f5ff02e05ca310c5d667',
    after: 'af41ab5ff9a3cde46cb2fb1525f15c793671ef85b3a799b7823462e0f1b611a3',
    promptRevised: true,
  },
  EDX_9FM0_2022_JUNE_P3D_Q03_U03: {
    before: 'b93fa89921e11906fbc1752d9aae35d62b68ebc66a3ee177d32ffea5192cd684',
    after: 'f9d47796e1af3c2c70afcd5afb692d27de4ca5acda926cde974df1796e15c07a',
    promptRevised: false,
  },
  EDX_9FM0_2023_JUNE_P4D_Q08_U03: {
    before: 'eae8b368e8bdb8a21b491bbb49540bc33c3ad78ebdabb4ffd180736fa3f6b991',
    after: 'f3d67c9f9c1650a7a8d0e779b8cee9be7181f52d4bc6be5879520f5990909135',
    promptRevised: false,
  },
  EDX_9FM0_2023_JUNE_P2_Q04_U02: {
    before: '6a317bb7abea86c978c8489a4ee21aee3ca174bb7c3354561d3130de285f464e',
    after: 'ad4f03f1789f2b25cceb396d8f7363630c89eb4f7d0aed6dbc967b64b895057b',
    promptRevised: true,
  },
  // Sport: old exports retain their original selection and mark schemes.
  OCR_CTECSPORT_2021_JANUARY_U1_Q20_b: {
    before: '4d0a67748f159e56e1156c39fc8836cabb471fd5422961730bd7ec305e0bd557',
    after: 'edbd40ef5f14678e1904676c67745266156d91c36ba24004395ff52d2e400686',
    promptRevised: false,
  },
  OCR_CTECSPORT_2022_JANUARY_U1_Q20_a: {
    before: '8924b75996243a17e8192ad4c2ad5c9fd1c45bec8c0a33a2dd08084703a01d14',
    after: '024e86af3593e923168e2e3a1bec136c713f76a3c79255b5f97a4bdbb78a257a',
    promptRevised: true,
  },
  OCR_CTECSPORT_2022_JANUARY_U1_Q20_b: {
    before: 'cfccaab6971d2df0a18f6d95314c131e6f46f8b5599d70d7a2b6f38798787496',
    after: 'd4ad9c142e32336e6c7b2c4e96493f9bb286b675f4868ce24e435ad2cf4e814b',
    promptRevised: false,
  },
  OCR_CTECSPORT_2023_JUNE_U1_Q12_b: {
    before: '9cf737e8c2e06ddf78793d8ad658e3f632456f93101f32a3bda404113d2414d8',
    after: 'b8e873f9a6a9cc25ae2527d1d3992c6ca4825015f4ed6412d79d374fd893620b',
    promptRevised: true,
  },
  OCR_CTECSPORT_2024_JUNE_U3_Q01_d_ii: {
    before: 'aee7b4e18dd76b5b74efa711ed2a2f399a6e3f1e8ff46dbff6965bee90ed37a6',
    after: 'a2c5722a27c6ea8d4b613bb87125eaa2b41c5df1adae37caa5add9150bd7b067',
    promptRevised: false,
  },
};

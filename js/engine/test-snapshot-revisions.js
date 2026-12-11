// Reviewed revisions retain the same paper, scored part, mark tariff and scheme.
// Require the exact old and revised fingerprints so future unreviewed changes
// cannot inherit these exceptions.
export const testSnapshotRevisions = {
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
  // Pearson 4PM1 Q4: restore the plotting grid and the region definition, retaining the scored parts.
  EDX_4PM1_2025_JUNE_01_Q04_U01: {"before":"dafd1d49a117612c77483d3f32e4b85d08e4b1fd051b6d05cee1012d23ecd890","after":"46030872f24660c65beb62cc8a2b9587295cdbfe76538fd846f32ed1d9893fe1","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q04_U02: {"before":"1f7bd31f58bdf5a0a7803b9611f6534a0bf94df3322af10c01b93d540c128e5e","after":"201da04e8ab888c97b1995f744ed445870ab092ffa7057608154560ea3ef1da6","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q04_U03: {"before":"120732b891ebfc58bd916ec31218f3cf38bc9225fd206d178c3da1efdfe9aa0f","after":"fd7761818b90738c6f42708feb29e8cd0f2e53a4ba389b810846bd2875e8d08c","promptRevised":true},
  // Pearson 4PM1 Q6: keep the three binomial expansion steps in their printed order.
  EDX_4PM1_2025_JUNE_01_Q06_U01: {"before":"9917c7c2c6401ced223c02db0eebb4be91bcc10aee02e83772e90d8c8ed8f0d8","after":"13380dd13680aa2b1b453a4b691eb6478b46c9d565f777fdef5e6c2f6a3e76c6","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q06_U02: {"before":"1adc25c1c7cadbb0ebdb5c0154a868e94d9a46c9c52b1c79506a8a637199281c","after":"a818d456766f72b73b62b6f2b134f7b40272576fbcebf12acd6719ed0c8ca661","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q06_U03: {"before":"e6fb43de1868cf2c8a80168b6796b153cfcf4fb770b88d912e69280cae22d1c5","after":"ceb1bae572bdd06484930b2aeceaecba8fe7004aecb597dcc796859011fec608","promptRevised":true},
  // Pearson 4PM1 Q1–3: exact standalone context and complete official scheme guidance.
  EDX_4PM1_2025_JUNE_01_Q01_U02: {"before":"1ebc5407efd63373d9aa3237258aff00fcf92f5ff0a487874e640dac11e8c02d","after":"a36d918faa34669812620a3e0d2310a5fd299d2086866486071537a054bfefd0","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q02_U02: {"before":"77795539775e3234ffd2f6569bacfa1c114aa56b1988203d2126f99137ff1b4e","after":"1ceaf5d80a45f781ed5890247a653e912e7eca7b9027b652ed1ed6aa9d5d7b52","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q02_U03: {"before":"4482c64392d01e4db0977b974f3305f5ffe461c61df7a9e82fbe510a5e035aaf","after":"74a0810d57dd3cdedfc1306ede1fa9e128414dfa693b7715c7fee699105c9cb0","promptRevised":true},
  EDX_4PM1_2025_JUNE_01_Q03_U01: {"before":"6a6c05db53f75a6e3502ae0b172a58f245741722620b0a08992db071d03c6183","after":"d38780bba036fcc46082356fdf0e9e3471c6669ea94fd2fd58f04808da557581","promptRevised":false},
  // Pearson 4PM1 plotting family and the supplied factorisation alternative.
  EDX_4PM1_2025_JUNE_01_Q09_U03: {"before":"028bed279a8d05f3d0fb8ff02ebf0f72ca90ccae52918f18c6a62c04a9d5b9e3","after":"00d1aa30cf9fc0b58d6a839c23c49fada74790159c115297bb6b6bda2b7c9b91","promptRevised":true},
  EDX_4PM1_2019_JUNE_02R_Q05_U01: {"before":"928640fd5f9a9f3313aeeda25187fc43302da46a87441287b285935a7900a9b7","after":"d4e4bc745fa377c47e7addafeaed92a235e836927de89fde8d3815cc2192446c","promptRevised":true},
  EDX_4PM1_2019_JUNE_02R_Q05_U02: {"before":"79de6c357ef968b95aceb5ea2c82a029a309ba3ebb0c0061eeb944e9530491fe","after":"e3c150c38f0fdd09e9eebb50e9bc36f2a79e33a1b17f8a2e5743f2bd07a070b5","promptRevised":true},
  EDX_4PM1_2019_JUNE_02R_Q05_U03: {"before":"03121757883df5b2c229b9c9d846a51c1f295144540a99c4797fef4ffed64124","after":"b6e4e0743f6c5cae54323679be416d81464b409550ed285f008be092e49641ff","promptRevised":true},
  EDX_4PM1_2022_JANUARY_01_Q04_U01: {"before":"1fa21fcc468fc5a4743262107585e29b5097bcc61f6f1751eb58d59b3fcfbdc5","after":"2c3aab3b80decfa98adfd6b6a55a4492a2caf578428ce9254c6f55a54d77b9d3","promptRevised":true},
  EDX_4PM1_2022_JANUARY_01_Q04_U02: {"before":"be3a310d4ab0bded097d23294bb6e995a2555565fa9363021ad8c1e24b8ddf96","after":"e419b058fdcf229db7c1f575818f4f41b5d07e3724b27ba7f7c9d9e8be86356d","promptRevised":true},
  EDX_4PM1_2022_JANUARY_01_Q04_U03: {"before":"6c4a6f022aadc63a2e50c12ecdcd03a605c5fb0b343dab23196e843fcf15a186","after":"1a135024fa33032f7f09e7acdd1f48e65c509a6ad68dcb17f524f0d34e2210e0","promptRevised":true},
  EDX_4PM1_2023_NOVEMBER_02_Q04_U01: {"before":"59bb95b97a54f158278198239b3c37a548278773cf56865c5d99d47d58462a6b","after":"f1288c97ad393b86631fb96a1c194830a53401a7788faed754ccc4c6afa2a61b","promptRevised":true},
  EDX_4PM1_2023_NOVEMBER_02_Q04_U02: {"before":"d800c180ee65c585361e7c8b323f4035ae70031a89bf4e071bd2d53627b180dd","after":"5b1610720e0f5ad3ddd4cb3cb8c92c09153df77b1623cd440fe147c3f04240a0","promptRevised":true},
  EDX_4PM1_2023_NOVEMBER_02_Q04_U03: {"before":"c6e2d388553656a780da15bcd440a27bcff56fdcbaff40411ede6f19d9e162df","after":"e4dd42e30a2b2c4b74b8eee984bf529d97ece1d78b92a540be80ea974493878d","promptRevised":true},
  EDX_4PM1_2020_JANUARY_01_Q02_U01: {"before":"e4333c910c194cc473c66b96479b876c1b8d2398ca513eeba28dfdd3b50fa733","after":"4a43e04f73f09b9fed35801da07daba72e3db180859141b83da346e06d6f1a64","promptRevised":true},
  EDX_4PM1_2020_JANUARY_01_Q02_U02: {"before":"d1ef568215af625811517cfec0dc278837a6de5d4be07750b3ff3dcdcc8c28e2","after":"c0fe4aa2d8995c3a90286d48c9b539117004f78e42729b2b8c5beede44d4d596","promptRevised":true},
  EDX_4PM1_2020_NOVEMBER_01_Q02_U01: {"before":"f0e6ddd379255d4369938250607f65e367ab2777c3be1d1d83fe19637f4a54c9","after":"a8550eded2aa03fa3e38c2fe74e34f66d6d2ba5e28d232971fd940ae4ce0f846","promptRevised":true},
  EDX_4PM1_2020_NOVEMBER_01_Q02_U02: {"before":"f4076d21f49e70dc11c20fceb6f7262fe362a8d35f62e0cf329623c65f142d81","after":"575656eb43472459302cb0646204ff7b4fa6781fbaf628e172c4e38d779e0593","promptRevised":true},
  EDX_4PM1_2020_JANUARY_02R_Q02_U01: {"before":"5d788e669ed7a67b8ffd7ea5874eceb3c12cadb18b6edcf5ae27dd237ddfa701","after":"7160fd24b5470eed99b79e47150d8ac927affd5b3203e8b0843ce9d1eaa07bb3","promptRevised":true},
  EDX_4PM1_2020_JANUARY_02R_Q02_U02: {"before":"dffb3f58d7664326d764c56c21dc3778acfcdf002149e9d9793825ae5f730a2d","after":"df5f37f8018e6de4ede63ba6ebca87e91df6fc501cf995cbf630f80a94a37092","promptRevised":true},
  EDX_4PM1_2022_JANUARY_01R_Q01_U01: {"before":"88887bfe634b4260efd3e6d8c83724c43ff91a8e3d1c4bcf4c1bf488c30952b7","after":"a3be95f1ecd31a566870ee6e37d8b921030a312851191f9dcc654b1f8a77fcbe","promptRevised":true},
  EDX_4PM1_2023_JUNE_02_Q05_U01: {"before":"d34be621bd4dfc8156b6363141a51d84f3d260d0392111f4c3ec5411eacf9ad2","after":"8594e9136c2644bef280de139e657b4f0417f40a7b10d011f3c7c1ca3d7c6727","promptRevised":true},
  EDX_4PM1_2024_NOVEMBER_01_Q01_U01: {"before":"3bf5d6a2e9bee9dcda90c7549ffe83d08f43d966e74babcb31e44efb75148712","after":"f5b261de32ed01f96c6d7e9463959d873fa36be9bd403e7c64c75e0ea7e1de23","promptRevised":true},
  EDX_4PM1_2024_NOVEMBER_01_Q01_U02: {"before":"ce2534431b8ccdea9b9fa6c5cca8ffcfc2970fa73d5d002ab1386cc285441954","after":"20306ac5beeb493e23eeadba7f24856418772cd69ad4473b98c19dbb25542126","promptRevised":true},
  EDX_4PM1_2025_NOVEMBER_01_Q05_U01: {"before":"90d6614f8a36520b84b564805013ae5bf0fc0254cb64ee0b9e8f662a27a5a682","after":"ceb278b694fa4f05a8e177f9811d64c6b7b88e38bef51e475ba2daba4d10d2e2","promptRevised":true},
  EDX_4PM1_2025_NOVEMBER_01_Q05_U02: {"before":"16489d0f575f53f7a0491861d1ebe196bda924ff3f383a5e97365a4a8bc964f0","after":"163b4629beac2ef43043ddc6bbac78d167c145a6b40c5a2dae8d86ccb44b9749","promptRevised":true},
  EDX_4PM1_2025_NOVEMBER_01_Q05_U03: {"before":"a4122caf400a9f369e38aa5adaf630ac7190e1fc08412d6173d14aea4c721a00","after":"b00665f08d0b4379ef98e2ff30a42c04191a0107b7d5d3ba3dc76581dc3ea84b","promptRevised":true},
};

// 立体房间的取景。box 是原图上的一块（左,上,右,下，像素），d 是那件东西离镜头的米数。
// layers：点到这一层等于点到什么；其余位置沿用图片版的热区。lights：灯火（x,y,远近,光晕半径）。
window.ROOM3D_CONFIG = {
  ver: '2',   // 房间文件（room/*3d*、view_*）换过就加一，手机才会重新下载
  study: {
    files: 6, depth: 5.6, sway: .62, fit: 'width',
    views: {
      wall: { box: [30, 500, 372, 960], d: 6.4, label: '世界模型墙 · 点一张海报' },
      desk: { box: [165, 1035, 600, 1420], d: 3.8, label: '书桌' },
      shelf: { box: [380, 690, 712, 960], d: 7.0, label: '书架' },
      window: { box: [712, 370, 941, 1020], d: 5.6, label: '夜窗' },
    },
    // 看板上九张海报在原图里的位置：左,上,右,下
    posters: { board_cosmos: [38, 508, 172, 607], board_stars: [38, 607, 185, 688], board_elements: [38, 688, 186, 830], board_earth: [38, 832, 166, 945], board_life: [186, 520, 273, 822], board_human: [274, 535, 370, 696], board_world_map: [274, 696, 370, 790], board_planet: [166, 824, 268, 940], board_civilization: [268, 790, 370, 902] },
    layers: { L_celestial: 'celestial', L_psychology_book: 'psychology', L_sociology_book: 'sociology', L_philosophy_book: 'philosophy', L_world_map: 'map' },
    zone: (x, y) => x > 715 && y < 1020 ? 'window' : y > 1030 ? 'desk' : x < 375 ? 'wall' : y > 390 ? 'shelf' : null,
    lights: [[446, 377, 4.4, 26], [392, 394, 4.6, 24], [498, 394, 4.6, 24], [363, 427, 4.6, 24], [523, 427, 4.6, 24], [384, 445, 4.5, 24], [502, 445, 4.5, 24], [185, 434, 5.9, 34], [733, 692, 6.8, 34], [913, 886, 4.7, 40]],
  },
  gallery: {
    files: 33, depth: 6.6, sway: .6, fit: 'height', start: 800,
    views: {
      left: { box: [222, 270, 602, 680], d: 6.9, label: '工作台' },
      cases: { box: [590, 300, 1185, 570], d: 6.8, label: '生命与文明' },
      right: { box: [1190, 300, 1630, 655], d: 7.0, label: '货币与战争' },
      art: { box: [1235, 140, 1580, 300], d: 7.1, label: '画' },
      corner: { box: [1615, 345, 1774, 755], d: 6.0, label: '权力 · 科学 · 追问' },
    },
    layers: {},
    zone: (x, y) => y < 290 && x > 1200 && x < 1600 ? 'art' : y < 260 ? null : x < 210 ? null : x < 596 ? 'left' : x < 1186 ? 'cases' : x < 1620 ? 'right' : 'corner',
    lights: [[394, 356, 6.9, 34], ...[681, 766, 848, 928, 1006, 1085].map(x => [x, 331, 6.8, 22])],
  },
};

/** 优先加载 hd/ 目录下的 WebP，回退 PNG；srcset 供 Retina */
const HD_BASE = '/images/hd'

export function hdSrc(name) {
  const base = name.replace(/\.(png|webp)$/, '')
  const png = `${HD_BASE}/${base}.png`
  const webp = `${HD_BASE}/${base}.webp`
  return {
    webp,
    png,
    webpSrcset: `${webp} 1x, ${webp} 2x`,
    pngSrcset: `${png} 1x, ${png} 2x`,
    fallback: `/images/${base}.png`,
  }
}

export function pickPhotos(raw) {
  return {
    hero: hdSrc('dance-1.png'),
    feature: hdSrc('stage-split-2.png'),
    gallery: [
      hdSrc('pure-red-gold.png'),
      hdSrc('pure-fan.png'),
      hdSrc('stage-split-1.png'),
    ],
  }
}

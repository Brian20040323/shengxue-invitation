/** 一键导航至喜宴地点（高德 / 系统地图） */
const VENUE = {
  lat: 39.94054,
  lng: 116.43851,
  name: '蜂巢剧场·京庐荟',
  address: '北京市东城区东直门外大街十字坡西里甲3号',
}

export function openNavigation() {
  const { lat, lng, name } = VENUE
  const dest = encodeURIComponent(name)
  const ua = navigator.userAgent
  const isIOS = /iPhone|iPad|iPod/i.test(ua)
  const isAndroid = /Android/i.test(ua)

  // 高德导航 URI：callnative=1 优先唤起 App 并开始导航
  const amapNav = `https://uri.amap.com/navigation?to=${lng},${lat},${dest}&mode=car&callnative=1&src=shengxue-invitation`

  if (isIOS) {
    window.location.href = `maps://?daddr=${lat},${lng}&dirflg=d`
    setTimeout(() => { window.location.href = amapNav }, 600)
    return
  }

  if (isAndroid) {
    window.location.href = `androidamap://route?sourceApplication=shengxue&dlat=${lat}&dlon=${lng}&dname=${dest}&dev=0&t=0`
    setTimeout(() => { window.location.href = amapNav }, 600)
    return
  }

  window.location.href = amapNav
}

export { VENUE }

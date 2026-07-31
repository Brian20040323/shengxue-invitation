<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Swiper, SwiperSlide } from 'swiper/vue'
import { Pagination, Mousewheel } from 'swiper/modules'
import 'swiper/css'
import 'swiper/css/pagination'
import { invitation as inv } from './data/invitation.js'
import { openNavigation } from './utils/map.js'
import { pickPhotos } from './utils/photos.js'
import { themes, applyTheme, DEFAULT_THEME } from './themes.js'
import SideDeco from './components/SideDeco.vue'
import CornerOrnaments from './components/CornerOrnaments.vue'
import HdPicture from './components/HdPicture.vue'
const modules = [Pagination, Mousewheel]
const activeIndex = ref(0)
const toast = ref('')
const submitting = ref(false)
const photos = pickPhotos()
const sideCover = themes[DEFAULT_THEME].side.cover

const form = reactive({
  name: '',
  guests: '',
})

function showToast(msg) {
  toast.value = msg
  setTimeout(() => { toast.value = '' }, 2800)
}

async function submitRsvp() {
  if (!form.name.trim()) {
    showToast('请填写姓名')
    return
  }
  const guests = Math.floor(Number(form.guests))
  if (!Number.isFinite(guests) || guests < 1) {
    showToast('请填写出席人数')
    return
  }
  submitting.value = true
  try {
    const res = await fetch('/api/rsvp', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: form.name.trim(),
        guests,
      }),
    })
    if (!res.ok) throw new Error('fail')
    showToast('已敬悉，恭候光临')
    form.name = ''
    form.guests = ''
  } catch {
    showToast('提交失败，请稍后再试')
  } finally {
    submitting.value = false
  }
}

async function shareHint() {
  // 微信会把「中文路径」截断成只剩域名；分享必须用纯英文 URL，中文写在上一行
  const link = `${window.location.origin}/invite`
  const title = '升学宴邀请函'
  const text = `【升学宴邀请函】\n${link}\n彭豪桢 · 2026北舞校考专业全国第一\n八月九日 · 东直门蜂巢剧场\n诚邀莅临`
  try {
    if (navigator.share) {
      await navigator.share({ title, text, url: link })
      return
    }
  } catch { /* user cancelled or unsupported */ }
  try {
    await navigator.clipboard.writeText(text)
    showToast('邀请链接已复制，可粘贴转发')
  } catch {
    showToast('请点右上角 ··· 转发给亲友')
  }
}

onMounted(() => {
  document.title = '升学宴邀请函'
  applyTheme(DEFAULT_THEME)
  // 有人正在看邀请函时顺带保活，降低下一位冷启动概率
  const ping = () => {
    if (document.visibilityState !== 'visible') return
    fetch('/api/health', { cache: 'no-store' }).catch(() => {})
  }
  ping()
  const timer = setInterval(ping, 3 * 60 * 1000)
  document.addEventListener('visibilitychange', ping)
  window.addEventListener('beforeunload', () => clearInterval(timer))
})
</script>

<template>
  <div class="invitation-root">
    <Swiper
      class="invitation-swiper"
      direction="vertical"
      :modules="modules"
      :pagination="{ clickable: true }"
      :mousewheel="true"
      :speed="520"
      :preload-images="false"
      :watch-slides-progress="true"
      @slide-change="(s) => (activeIndex = s.activeIndex)"
    >
      <!-- 封面 · 剧场节目单 -->
      <SwiperSlide>
        <section class="panel panel--cover">
          <div class="panel__paper-texture" aria-hidden="true" />
          <CornerOrnaments />
          <SideDeco :left="sideCover[0]" :right="sideCover[1]" />
          <div class="panel__content cover-layout">
            <header class="cover-head cover-head--enter">
              <p class="cover-venue">东直门 · 蜂巢剧场</p>
              <h1 class="display-name">{{ inv.studentName }}</h1>
              <p class="art-caption">升学喜宴</p>
              <div class="rule" />
              <p class="cover-meta">
                {{ inv.achievement.year }} · {{ inv.achievement.school }}
                <span class="cover-meta__rank">{{ inv.achievement.rank }}</span>
              </p>
            </header>
            <div class="cover-photo-wrap">
              <HdPicture
                :src="photos.hero"
                :alt="`${inv.studentName} 民族舞`"
                loading="eager"
                fetchpriority="high"
              />
              <p class="cover-photo-caption">{{ inv.event.shortDate }} · {{ inv.event.timeLabel }}</p>
            </div>
          </div>
          <p v-if="activeIndex === 0" class="nav-hint">上滑</p>
        </section>
      </SwiperSlide>

      <!-- 邀请正文 -->
      <SwiperSlide>
        <section class="panel">
          <div class="panel__paper-texture" aria-hidden="true" />
          <CornerOrnaments />
          <SideDeco left="诚邀" right="同贺" />
          <div class="panel__content invite-layout">
            <h2 class="lead">{{ inv.salutation }}</h2>
            <div class="ink-divider" aria-hidden="true" />
            <p class="prose prose--compact">
              {{ inv.bodyLeft }}
            </p>
            <p class="prose prose--compact prose--second">
              {{ inv.bodyRight }}
            </p>
          </div>
        </section>
      </SwiperSlide>

      <!-- 成就 -->
      <SwiperSlide>
        <section class="panel panel--dark">
          <CornerOrnaments dark />
          <SideDeco left="北舞状元" right="民族舞" dark />
          <div class="panel__content achievement-block">
            <div class="achievement-copy">
              <p class="achievement-highlight">{{ inv.achievement.honor }}</p>
              <p class="achievement-detail">
                {{ inv.achievement.year }} · {{ inv.achievement.school }}<br />
                {{ inv.achievement.rank }}
              </p>
            </div>
            <HdPicture
              v-if="activeIndex >= 2"
              :src="photos.feature"
              :alt="`${inv.studentName} 舞台`"
              img-class="achievement-photo"
            />
          </div>
        </section>
      </SwiperSlide>

      <!-- 家长敬邀 -->
      <SwiperSlide>
        <section class="panel">
          <div class="panel__paper-texture" aria-hidden="true" />
          <CornerOrnaments />
          <SideDeco left="敬邀" right="同贺" />
          <div class="panel__content parents-layout">
            <p class="prose prose--compact">
              {{ inv.parentsBody }}
            </p>
            <div class="ink-divider" aria-hidden="true" />
            <div class="parents-names">
              父亲　{{ inv.parents.father }}<br />
              母亲　{{ inv.parents.mother }}
            </div>
            <div class="parents-footer">
              <p class="parents-place">{{ inv.event.shortDate }} · 蜂巢剧场</p>
              <div class="stamp" aria-hidden="true">敬<br />邀</div>
            </div>
          </div>
        </section>
      </SwiperSlide>

      <!-- 舞照 -->
      <SwiperSlide>
        <section class="panel panel--dark">
          <CornerOrnaments dark />
          <SideDeco left="舞韵" right="瞬间" dark />
          <div class="panel__content gallery-layout">
            <h2 class="lead lead--light">舞影流光</h2>
            <div class="rule rule--light" />
            <div class="gallery-grid">
              <template v-if="activeIndex >= 3">
                <HdPicture
                  v-for="(src, i) in photos.gallery"
                  :key="i"
                  :src="src"
                  :alt="`${inv.studentName} 舞姿`"
                />
              </template>
            </div>
          </div>
        </section>
      </SwiperSlide>

      <!-- 赴宴 -->
      <SwiperSlide>
        <section class="panel">
          <div class="panel__paper-texture" aria-hidden="true" />
          <CornerOrnaments />
          <SideDeco :left="`${inv.event.shortDate}`" right="恭候" />
          <div class="panel__content event-sheet">
            <h2 class="lead">恭候莅临</h2>
            <div class="rule" />

            <dl class="event-card">
              <div class="event-row">
                <dt>时间</dt>
                <dd>{{ inv.event.date }}　{{ inv.event.timeLabel }}</dd>
              </div>
              <div class="event-row">
                <dt>地点</dt>
                <dd>{{ inv.event.venue }}<br />{{ inv.event.restaurant }}</dd>
              </div>
            </dl>

            <button type="button" class="map-link" @click="openNavigation">
              导航至会场
            </button>

            <div class="rsvp-block">
              <p class="rsvp-label">敬请回复</p>
              <form class="rsvp-form" @submit.prevent="submitRsvp">
                <label>
                  姓名
                  <input v-model="form.name" type="text" placeholder="请填写您的姓名" autocomplete="name" required />
                </label>
                <label>
                  出席人数
                  <input
                    v-model="form.guests"
                    type="number"
                    min="1"
                    step="1"
                    inputmode="numeric"
                    placeholder="请填写几位"
                    required
                  />
                </label>
                <button class="btn-submit" type="submit" :disabled="submitting">
                  {{ submitting ? '提交中…' : '确认出席' }}
                </button>
              </form>
              <button class="btn-share" type="button" @click="shareHint">转赠亲友</button>
            </div>
          </div>
        </section>
      </SwiperSlide>
    </Swiper>

    <p v-if="toast" class="toast" role="status">{{ toast }}</p>
  </div>
</template>

<template>
  <div class="login">
    <div class="split">
      <div class="left">
        <div class="grid"></div>
        <div class="vignette"></div>
        <div class="orb"></div>
        <div class="orb orb2"></div>

        <div class="left-inner">
          <div class="hero">
            <div class="hero-icon">
              <div class="ripple r1"></div>
              <div class="ripple r2"></div>
              <div class="ripple r3"></div>
              <div class="hero-ring"></div>
              <div class="hero-ring ring2"></div>
              <div class="hero-ring ring3"></div>
              <div class="hero-core">FD</div>
            </div>
            <div class="hero-title">货运调度系统</div>
            <div class="hero-sub">Freight Dispatch Security Console</div>
            <div class="hero-dots">
              <span class="dot"></span><span class="dot"></span><span class="dot"></span>
            </div>
          </div>
        </div>
      </div>

      <div class="right">
        <div class="panel">
          <div class="card-title">
            <div class="h">用户登录</div>
            <div class="s">请选择角色并输入账号密码</div>
          </div>

        <el-form :model="form" :rules="rules" @submit.prevent="onSubmit">
          <el-form-item prop="role">
            <el-select v-model="form.role" size="large" placeholder="选择角色">
              <el-option label="管理员" value="admin" />
              <el-option label="调度员" value="dispatcher" />
              <el-option label="司机" value="driver" />
            </el-select>
          </el-form-item>
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="用户名" size="large" autocomplete="username" clearable />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码"
              size="large"
              show-password
              autocomplete="current-password"
              @keyup.enter="onSubmit"
            />
          </el-form-item>

          <div class="row">
            <el-checkbox v-model="remember">记住账号</el-checkbox>
          </div>

          <el-button class="login-btn" type="primary" size="large" :loading="loading" @click="onSubmit">
            登录
          </el-button>
        </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { ElMessage } from 'element-plus'

const auth = useAuthStore()
const router = useRouter()
const form = reactive<{ role: 'admin' | 'dispatcher' | 'driver'; username: string; password: string }>({
  role: 'dispatcher',
  username: '',
  password: '',
})
const loading = ref(false)
const remember = ref<boolean>(localStorage.getItem('remember_username') === '1')
const rules = {
  role: [{ required: true, message: '请选择角色' }],
  username: [{ required: true, message: '请输入用户名' }],
  password: [{ required: true, message: '请输入密码' }],
}

onMounted(() => {
  const saved = localStorage.getItem('saved_username')
  if (saved) form.username = saved
})

async function onSubmit() {
  if (!form.username || !form.password) return
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    if (remember.value) {
      localStorage.setItem('remember_username', '1')
      localStorage.setItem('saved_username', form.username)
    } else {
      localStorage.setItem('remember_username', '0')
      localStorage.removeItem('saved_username')
    }
    ElMessage.success('登录成功')
    router.push('/')
  } catch (e: unknown) {
    const msg = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '登录失败'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login {
  min-height: 100vh;
  display: flex;
  position: relative;
  overflow: hidden;
  background: #fff;
}

.split {
  width: 100%;
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1fr 1fr;
}

.left {
  position: relative;
  overflow: hidden;
  background: radial-gradient(900px 520px at 35% 30%, rgba(63, 94, 251, 0.35), transparent 60%),
    radial-gradient(800px 520px at 70% 70%, rgba(70, 215, 255, 0.22), transparent 62%),
    linear-gradient(180deg, #0b1220 0%, #0a1630 50%, #08152b 100%);
}

.grid {
  position: absolute;
  inset: -20%;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.07) 1px, transparent 1px);
  background-size: 56px 56px;
  transform: rotate(10deg);
  opacity: 0.35;
  animation: gridDrift 18s linear infinite;
}

.vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 50% 50%, transparent 35%, rgba(0, 0, 0, 0.65) 85%);
  pointer-events: none;
}

.orb {
  position: absolute;
  width: 520px;
  height: 520px;
  border-radius: 999px;
  left: 50%;
  top: 44%;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle at 30% 30%, rgba(255, 255, 255, 0.10), rgba(59, 130, 246, 0.0) 62%);
  filter: blur(2px);
  opacity: 0.9;
  animation: orbPulse 6.5s ease-in-out infinite;
}

.orb2 {
  width: 640px;
  height: 640px;
  top: 46%;
  opacity: 0.55;
  animation-duration: 8.5s;
}

.left-inner {
  position: relative;
  height: 100%;
  display: grid;
  place-items: center;
  padding: 40px;
}

.hero {
  text-align: center;
  color: rgba(255, 255, 255, 0.92);
  transform: translateZ(0);
}

.hero-icon {
  position: relative;
  width: 104px;
  height: 104px;
  margin: 0 auto 18px;
  display: grid;
  place-items: center;
  overflow: visible;
}

.ripple {
  position: absolute;
  inset: -10px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  opacity: 0;
  animation: rippleOut 2.6s ease-out infinite;
  box-shadow:
    0 0 18px rgba(99, 102, 241, 0.10),
    0 0 40px rgba(59, 130, 246, 0.08);
  filter: blur(0.15px);
  z-index: 0;
}
.ripple.r2 {
  animation-delay: 0.85s;
}
.ripple.r3 {
  animation-delay: 1.7s;
}

.hero-ring {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.05) inset;
  animation: ringSpin 10s linear infinite;
  z-index: 1;
}
.hero-ring.ring2 {
  inset: -14px;
  opacity: 0.65;
  animation-duration: 14s;
  animation-direction: reverse;
}
.hero-ring.ring3 {
  inset: -28px;
  opacity: 0.35;
  animation-duration: 18s;
}

.hero-core {
  width: 64px;
  height: 64px;
  border-radius: 20px;
  display: grid;
  place-items: center;
  font-weight: 900;
  letter-spacing: 1px;
  background: rgba(255, 255, 255, 0.10);
  border: 1px solid rgba(255, 255, 255, 0.14);
  backdrop-filter: blur(8px);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.25);
  z-index: 2;
  animation: coreBreathe 3.2s ease-in-out infinite;
}

.hero-title {
  font-size: 32px;
  font-weight: 800;
  margin-top: 6px;
}

.hero-sub {
  font-size: 13px;
  opacity: 0.65;
  margin-top: 10px;
}

.hero-dots {
  margin-top: 18px;
  display: inline-flex;
  gap: 6px;
  opacity: 0.55;
}
.dot {
  width: 4px;
  height: 4px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.9);
}

.right {
  background: #fff;
  display: grid;
  place-items: center;
  padding: 24px;
}

.panel {
  position: relative;
  width: min(420px, 92%);
  animation: cardIn 560ms cubic-bezier(.22,.9,.2,1) both;
  will-change: transform, opacity;
}

.card-title {
  margin-bottom: 14px;
}
.card-title .h {
  font-size: 20px;
  font-weight: 900;
  color: #0f172a;
}
.card-title .s {
  font-size: 12px;
  color: #64748b;
  margin-top: 4px;
}

.row {
  display: flex;
  justify-content: flex-start;
  align-items: center;
  margin: 6px 0 14px;
}

.login-btn {
  width: 100%;
  border-radius: 12px;
  height: 44px;
  transition: transform 180ms ease, box-shadow 180ms ease, filter 180ms ease;
}

.login-btn:hover {
  transform: translateY(-0.5px);
  box-shadow: 0 12px 26px rgba(37, 99, 235, 0.22);
  filter: saturate(1.05);
}

.quick {
  display: none;
}

@media (max-width: 520px) {
  .split {
    grid-template-columns: 1fr;
  }
  .left {
    display: none;
  }
}

@keyframes cardIn {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.985);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes bgDrift {
  0% {
    filter: hue-rotate(0deg) saturate(1);
  }
  100% {
    filter: hue-rotate(10deg) saturate(1.06);
  }
}

@keyframes gridDrift {
  0% {
    transform: rotate(10deg) translate3d(0, 0, 0);
  }
  100% {
    transform: rotate(10deg) translate3d(-56px, 56px, 0);
  }
}

@keyframes orbPulse {
  0% {
    transform: translate(-50%, -50%) scale(0.98);
    opacity: 0.75;
  }
  50% {
    transform: translate(-50%, -50%) scale(1.02);
    opacity: 0.95;
  }
  100% {
    transform: translate(-50%, -50%) scale(0.98);
    opacity: 0.75;
  }
}

@keyframes ringSpin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes rippleOut {
  0% {
    transform: scale(0.95);
    opacity: 0.0;
  }
  15% {
    opacity: 0.75;
  }
  70% {
    opacity: 0.18;
  }
  100% {
    transform: scale(2.2);
    opacity: 0.0;
  }
}

@keyframes coreBreathe {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.03);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes grainMove {
  0% {
    transform: translate3d(0, 0, 0);
  }
  25% {
    transform: translate3d(-2%, 1%, 0);
  }
  50% {
    transform: translate3d(1%, -2%, 0);
  }
  75% {
    transform: translate3d(2%, 2%, 0);
  }
  100% {
    transform: translate3d(0, 0, 0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .panel,
  .grid,
  .orb,
  .hero-ring,
  .grain,
  .login-btn {
    animation: none !important;
    transition: none !important;
  }
}
</style>

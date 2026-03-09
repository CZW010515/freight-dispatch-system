<template>
  <el-container class="layout">
    <el-header class="header">
      <div class="header-left">
        <div class="logo">FD</div>
        <div class="brand">
          <div class="title">货运调度系统</div>
          <div class="subtitle">Freight Dispatch Security Console</div>
        </div>
      </div>
      <div class="header-right">
        <span class="role-tag">{{ auth.user?.role_display }}</span>
        <el-dropdown @command="handleCommand">
          <span class="user">
            {{ auth.user?.username }}
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    <el-container class="body">
      <el-aside width="220px" class="aside">
        <el-menu :default-active="$route.path" router class="menu" :collapse-transition="false">
          <el-menu-item index="/dashboard">
            <el-icon><Odometer /></el-icon>
            <span>仪表盘</span>
          </el-menu-item>
          <template v-if="auth.isDispatcher || auth.isAdmin">
            <el-menu-item index="/orders">
              <el-icon><Document /></el-icon>
              <span>订单管理</span>
            </el-menu-item>
            <el-menu-item index="/routes">
              <el-icon><MapLocation /></el-icon>
              <span>路线规划</span>
            </el-menu-item>
            <el-menu-item index="/location">
              <el-icon><Location /></el-icon>
              <span>实时位置</span>
            </el-menu-item>
            <el-menu-item index="/dispatch-records">
              <el-icon><List /></el-icon>
              <span>调度记录</span>
            </el-menu-item>
          </template>
          <template v-if="auth.isDriver">
            <el-menu-item index="/driver">
              <el-icon><Van /></el-icon>
              <span>我的任务</span>
            </el-menu-item>
          </template>
        </el-menu>
      </el-aside>
      <el-main class="main">
        <div class="page-wrapper">
          <router-view />
        </div>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'
import { ArrowDown, Odometer, Document, MapLocation, Location, List, Van } from '@element-plus/icons-vue'

const auth = useAuthStore()
const router = useRouter()

function handleCommand(cmd: string) {
  if (cmd === 'logout') {
    auth.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout {
  height: 100vh;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  background: linear-gradient(120deg, #3b82f6, #2563eb);
  color: #fff;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.25);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  width: 36px;
  height: 36px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  letter-spacing: 1px;
}

.brand .title {
  font-size: 18px;
  font-weight: 700;
}

.brand .subtitle {
  font-size: 11px;
  opacity: 0.8;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.role-tag {
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.25);
  font-size: 12px;
}

.user {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
}

.body {
  height: calc(100vh - 64px);
}

.aside {
  background: rgba(255, 255, 255, 0.9);
  border-right: 1px solid #e5e7eb;
  backdrop-filter: blur(8px);
}

.menu {
  border-right: none;
}

.main {
  background: transparent;
  padding: 20px 24px;
  overflow: auto;
}

.page-wrapper {
  min-height: 100%;
}
</style>

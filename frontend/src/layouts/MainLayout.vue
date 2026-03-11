<template>
  <el-container class="layout">
    <el-header class="header">
      <div class="header-left">
        <div class="collapse-btn" @click="isCollapse = !isCollapse">
          <el-icon>
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
        </div>
        <div class="logo">FD</div>
        <div class="brand">
          <div class="title">货运调度系统</div>
          <div class="subtitle">Freight Dispatch Security Console</div>
        </div>
      </div>
      <div class="header-right">
        <el-dropdown @command="handleCommand">
          <span class="user">
            <span class="avatar">{{ userInitials }}</span>
            <span class="user-info">
              <span class="user-name">{{ auth.user?.username }}</span>
              <span class="user-role">{{ auth.user?.role_display }}</span>
            </span>
            <el-icon class="user-arrow"><ArrowDown /></el-icon>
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
      <el-aside :width="isCollapse ? '64px' : '220px'" class="aside">
        <el-menu
          :default-active="$route.path"
          router
          class="menu"
          :collapse="isCollapse"
          :collapse-transition="false"
        >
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
              <el-icon><Memo /></el-icon>
              <span>调度记录</span>
            </el-menu-item>
            <el-menu-item index="/security-events">
              <el-icon><Collection /></el-icon>
              <span>安全审计</span>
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
import { ref, computed } from "vue";
import { useAuthStore } from "../stores/auth";
import { useRouter } from "vue-router";
import { ElMessageBox } from "element-plus";
import {
  ArrowDown,
  Odometer,
  Document,
  MapLocation,
  Location,
  Memo,
  Collection,
  Van,
  Fold,
  Expand,
} from "@element-plus/icons-vue";

const auth = useAuthStore();
const router = useRouter();
const isCollapse = ref(false);

const userInitials = computed(() => {
  const name = auth.user?.username || "";
  if (!name) return "U";
  return name.slice(0, 2).toUpperCase();
});

async function handleCommand(cmd: string) {
  if (cmd === "logout") {
    try {
      await ElMessageBox.confirm("确定要退出当前账号吗？", "确认退出", {
        type: "warning",
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        autofocus: false,
      });
    } catch {
      return;
    }
    auth.logout();
    router.push("/login");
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
  padding: 0 28px;
  height: 56px;
  background: radial-gradient(
    circle at 0% 0%,
    #1f2937 0%,
    #1e3a8a 35%,
    #2563eb 65%,
    #eff6ff 115%
  );
  color: #fff;
  box-shadow:
    0 1px 0 rgba(255, 255, 255, 0.06),
    0 4px 16px rgba(0, 0, 0, 0.12);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.collapse-btn {
  width: 32px;
  height: 32px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  background: rgba(15, 23, 42, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #e5ebff;
  cursor: pointer;
  transition:
    background 0.2s,
    border-color 0.2s,
    transform 0.15s;
}
.collapse-btn:hover {
  background: rgba(15, 23, 42, 0.32);
  border-color: rgba(255, 255, 255, 0.4);
  transform: translateY(-1px);
}

.logo {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 14px;
  letter-spacing: 0.5px;
}

.brand .title {
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.brand .subtitle {
  font-size: 11px;
  opacity: 0.7;
  margin-top: 1px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 14px;
}

.role-tag {
  padding: 4px 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 12px;
  font-weight: 500;
}

.user {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 14px;
  border-radius: 999px;
  background: #f9fafb;
  border: 1px solid rgba(15, 23, 42, 0.06);
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.15);
  transition:
    background 0.2s,
    box-shadow 0.2s,
    transform 0.15s;
}
.user:hover {
  background: #ffffff;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.2);
  transform: translateY(-1px);
}

.avatar {
  width: 26px;
  height: 26px;
  border-radius: 999px;
  background: radial-gradient(circle at 30% 20%, #e0f2fe, #60a5fa);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  color: #0b1120;
}

.user-info {
  display: flex;
  flex-direction: column;
  line-height: 1.1;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  color: #111827;
}

.user-role {
  margin-top: 2px;
  font-size: 11px;
  color: #6b7280;
}

.user-arrow {
  color: #9ca3af;
  font-size: 16px;
}

.body {
  height: calc(100vh - 56px);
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
  padding: 20px 0 20px 24px;
  overflow: auto;
}

.page-wrapper {
  min-height: 100%;
}
</style>

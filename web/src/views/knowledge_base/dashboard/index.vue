<template>
  <div class="knowledge-base-dashboard" style="padding: 20px;">
    <!-- Dashboard Header -->
    <div class="dashboard-header" style="margin-bottom: 20px; display: flex; align-items: center; justify-content: space-between;">
      <div style="display: flex; align-items: center;">
        <el-button icon="Back" @click="goBack" style="margin-right: 15px;" circle></el-button>
        <div>
          <h2 style="margin: 0;">Knowledge Base Workspace</h2>
          <span style="color: #909399; font-size: 14px;" v-if="kbId">ID: {{ kbId }}</span>
        </div>
      </div>
      <div>
        <el-tag type="primary">Active</el-tag>
      </div>
    </div>

    <!-- Workspace Tabs -->
    <el-card shadow="never" class="workspace-card">
      <el-tabs v-model="activeTab" class="demo-tabs" @tab-click="handleTabClick">
        <el-tab-pane label="Documents" name="documents">
          <div style="padding: 40px; text-align: center; color: #909399;">
            <h3>Document Management</h3>
            <p>Fast-CRUD table for managing files in this Knowledge Base will go here.</p>
            <el-button type="primary" disabled>Upload Document</el-button>
          </div>
        </el-tab-pane>
        <el-tab-pane label="Q&A Pairs" name="qa">
          <div style="padding: 40px; text-align: center; color: #909399;">
            <h3>Q&A Pair Management</h3>
            <p>Manage question-answer datasets here.</p>
          </div>
        </el-tab-pane>
        <el-tab-pane label="Settings" name="settings">
          <div style="padding: 20px;">
            <h3>Configuration</h3>
            <p style="color: #606266;">Update embedding models, chat settings, or metadata.</p>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const kbId = ref<string | number>('');
const activeTab = ref('documents');

onMounted(() => {
  // Grab ID from query (or params if routed dynamically using ID in path)
  if (route.query.id) {
    kbId.value = route.query.id as string;
  } else if (route.params.id) {
    kbId.value = route.params.id as string;
  }
});

const handleTabClick = (tab: any, event: Event) => {
  console.log('Switched to tab:', tab.props.name);
};

const goBack = () => {
  router.push('/knowledge_base/portal');
};
</script>

<style scoped>
.workspace-card {
  min-height: 500px;
}
</style>

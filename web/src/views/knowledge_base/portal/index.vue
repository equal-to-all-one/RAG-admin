<template>
  <div class="knowledge-base-portal" style="padding: 20px;">
    <!-- Toolbar -->
    <div style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center;">
      <el-input 
        v-model="searchQuery" 
        placeholder="Search Knowledge Bases..." 
        style="max-width: 300px;" 
        clearable
        @clear="fetchData"
        @keyup.enter="fetchData"
      >
        <template #append>
          <el-button @click="fetchData">Search</el-button>
        </template>
      </el-input>
      <el-button type="primary" @click="openDialog()">
        Add New Knowledge Base
      </el-button>
    </div>

    <!-- Grid Layout -->
    <el-row :gutter="20" v-loading="loading">
      <el-col 
        :span="6" 
        v-for="item in knowledgeBases" 
        :key="item.id" 
        style="margin-bottom: 20px;"
      >
        <el-card shadow="hover" class="kb-card">
          <template #header>
            <div class="card-header">
              <span style="font-weight: bold; font-size: 1.1em;">{{ item.name }}</span>
            </div>
          </template>
          <div class="card-body" style="height: 80px; overflow: hidden; color: #606266; margin-bottom: 10px;">
            {{ item.description || 'No description provided.' }}
          </div>
          <div class="card-tags" style="margin-bottom: 15px;">
            <el-tag :type="VisibilityMapping[item.visibility]?.color || 'info'" size="small" style="margin-right: 5px;">
              {{ VisibilityMapping[item.visibility]?.label || 'Unknown' }}
            </el-tag>
            <el-tag :type="StatusMapping[item.status]?.color || 'info'" size="small">
              {{ StatusMapping[item.status]?.label || 'Unknown' }}
            </el-tag>
          </div>
          <div class="card-actions" style="display: flex; justify-content: space-between; align-items: center;">
            <el-button type="primary" link @click="goDashboard(item.id)">Manage</el-button>
            <span>
              <el-button type="primary" link @click="openDialog(item)">Edit</el-button>
              <el-popconfirm title="Are you sure to delete this?" @confirm="handleDelete(item.id)">
                <template #reference>
                  <el-button type="danger" link>Delete</el-button>
                </template>
              </el-popconfirm>
            </span>
          </div>
        </el-card>
      </el-col>
      <el-col v-if="!loading && knowledgeBases.length === 0" style="text-align: center; color: #909399; margin-top: 50px;">
        No Knowledge Bases found.
      </el-col>
    </el-row>

    <!-- Create/Edit Dialog -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? 'Edit Knowledge Base' : 'Add Knowledge Base'" 
      width="500px"
    >
      <el-form :model="form" :rules="rules" ref="kbFormRef" label-width="100px">
        <el-form-item label="Name" prop="name">
          <el-input v-model="form.name" placeholder="Enter name"></el-input>
        </el-form-item>
        <el-form-item label="Description" prop="description">
          <el-input type="textarea" v-model="form.description" placeholder="Enter description"></el-input>
        </el-form-item>
        <el-form-item label="Visibility" prop="visibility">
          <el-select v-model="form.visibility" placeholder="Select visibility">
            <el-option label="Private" :value="0"></el-option>
            <el-option label="Public" :value="1"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="Status" prop="status">
          <el-select v-model="form.status" placeholder="Select status">
            <el-option label="Disabled" :value="0"></el-option>
            <el-option label="Active" :value="1"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">Cancel</el-button>
          <el-button type="primary" @click="submitForm" :loading="submitLoading">Save</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { GetList, AddObj, UpdateObj, DelObj, VisibilityMapping, StatusMapping } from './api';

const router = useRouter();

const knowledgeBases = ref<any[]>([]);
const loading = ref(false);
const searchQuery = ref('');

// Dialog state
const dialogVisible = ref(false);
const isEdit = ref(false);
const submitLoading = ref(false);
const kbFormRef = ref();

const form = reactive({
  id: undefined,
  name: '',
  description: '',
  visibility: 1, // default Public? Or Private? Private makes sense.
  status: 1 // default Active
});

const rules = {
  name: [{ required: true, message: 'Please input name', trigger: 'blur' }],
  visibility: [{ required: true, message: 'Please select visibility', trigger: 'change' }],
  status: [{ required: true, message: 'Please select status', trigger: 'change' }]
};

const fetchData = async () => {
  loading.value = true;
  try {
    const params = searchQuery.value ? { name: searchQuery.value } : {};
    const res = await GetList(params);
    // Usually drf returns results in .data.data or .data depending on fast-crud adapter.
    // the generic template in simple projects usually puts arrays in res.data or res.data.data
    // I'll assume res.data exists or res.data.data as fallback.
    knowledgeBases.value = res?.data?.data || res?.data || [];
  } catch (error) {
    console.error('Fetch error:', error);
    ElMessage.error('Failed to load knowledge bases');
  } finally {
    loading.value = false;
  }
};

const openDialog = (item?: any) => {
  if (kbFormRef.value) {
    kbFormRef.value.resetFields();
  }
  if (item) {
    isEdit.value = true;
    form.id = item.id;
    form.name = item.name || '';
    form.description = item.description || '';
    form.visibility = item.visibility ?? 0;
    form.status = item.status ?? 1;
  } else {
    isEdit.value = false;
    form.id = undefined;
    form.name = '';
    form.description = '';
    form.visibility = 0;
    form.status = 1;
  }
  dialogVisible.value = true;
};

const submitForm = async () => {
  if (!kbFormRef.value) return;
  await kbFormRef.value.validate(async (valid: boolean) => {
    if (valid) {
      submitLoading.value = true;
      try {
        if (isEdit.value) {
          await UpdateObj(form);
          ElMessage.success('Updated successfully');
        } else {
          await AddObj(form);
          ElMessage.success('Added successfully');
        }
        dialogVisible.value = false;
        fetchData();
      } catch (error) {
        console.error('Submit error:', error);
        // Error messages are typically handled globally by interceptors, but generic fallback:
        ElMessage.error('Operation failed');
      } finally {
        submitLoading.value = false;
      }
    }
  });
};

const handleDelete = async (id: string | number) => {
  try {
    await DelObj(id);
    ElMessage.success('Deleted successfully');
    fetchData();
  } catch (error) {
    console.error('Delete error:', error);
  }
};

const goDashboard = (id: string | number) => {
  // Push to dashboard View. Will map in backend router as params or query. 
  // Using query for safety right now if param id is not in dynamic route string natively.
  router.push({ path: '/knowledge_base/dashboard', query: { id } });
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.kb-card {
  transition: all 0.3s;
}
.kb-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0,0,0,0.1) !important;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

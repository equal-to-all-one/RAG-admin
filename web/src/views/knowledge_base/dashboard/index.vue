<template>
	<div class="knowledge-base-dashboard">
		<div class="dashboard-header">
			<div class="header-main">
				<el-button icon="Back" circle @click="goBack" />
				<div>
					<h2>Knowledge Base Workspace</h2>
					<span v-if="kbId" class="muted">ID: {{ kbId }}</span>
				</div>
			</div>
			<el-tag type="primary">Active</el-tag>
		</div>

		<el-card shadow="never" class="workspace-card">
			<el-tabs v-model="activeTab">
				<el-tab-pane label="Documents" name="documents">
					<div class="document-toolbar">
						<div class="filters">
							<el-input
								v-model="searchForm.file_name"
								clearable
								placeholder="Search file name"
								class="search-input"
								@clear="fetchDocuments"
								@keyup.enter="fetchDocuments"
							/>
							<el-select v-model="searchForm.status" clearable placeholder="Status" class="status-select" @change="fetchDocuments">
								<el-option label="Uploaded" :value="1" />
								<el-option label="Disabled" :value="0" />
							</el-select>
							<el-button icon="Search" @click="fetchDocuments">Search</el-button>
							<el-button icon="Refresh" @click="refreshAll">Refresh</el-button>
							<el-tag v-if="isPollingStatuses" type="warning" effect="plain">Auto-refreshing</el-tag>
						</div>

						<el-upload
							accept=".pdf,.docx,.md,.txt"
							:before-upload="beforeUpload"
							:http-request="uploadDocument"
							:show-file-list="false"
							:disabled="uploading || !kbId"
						>
							<el-button type="primary" icon="UploadFilled" :loading="uploading" :disabled="!kbId">
								Upload Document
							</el-button>
						</el-upload>
					</div>

					<el-alert
						v-if="!kbId"
						title="Open this workspace from a knowledge base card before uploading documents."
						type="warning"
						show-icon
						:closable="false"
						class="workspace-alert"
					/>

					<el-table v-loading="loading" :data="documents" border class="document-table" empty-text="No documents found">
						<el-table-column type="index" label="#" width="60" />
						<el-table-column prop="file_name" label="File Name" min-width="220" show-overflow-tooltip />
						<el-table-column prop="file_type" label="Type" width="100">
							<template #default="{ row }">
								<el-tag size="small" type="info">{{ row.file_type || '-' }}</el-tag>
							</template>
						</el-table-column>
						<el-table-column prop="status" label="Document Status" width="150">
							<template #default="{ row }">
								<el-tag :type="documentStatusMeta(row.status).type">{{ documentStatusMeta(row.status).label }}</el-tag>
							</template>
						</el-table-column>
						<el-table-column prop="create_datetime" label="Created At" width="180" show-overflow-tooltip />
						<el-table-column label="Ingest Job" min-width="190">
							<template #default="{ row }">
								<div v-if="latestJobs[row.id]" class="job-cell">
									<el-tag :type="jobStatusMeta(latestJobs[row.id].status).type" size="small">
										{{ jobStatusMeta(latestJobs[row.id].status).label }}
									</el-tag>
									<span v-if="latestJobs[row.id].error_message" class="error-text">
										{{ latestJobs[row.id].error_message }}
									</span>
								</div>
								<el-button v-else link type="primary" @click="openStatus(row)">Load status</el-button>
							</template>
						</el-table-column>
						<el-table-column label="Actions" width="260" fixed="right">
							<template #default="{ row }">
								<el-button link type="primary" @click="openStatus(row)">Status</el-button>
								<el-button link type="primary" @click="openVersions(row)">Versions</el-button>
								<el-popconfirm title="Delete this document?" @confirm="deleteDocument(row)">
									<template #reference>
										<el-button link type="danger">Delete</el-button>
									</template>
								</el-popconfirm>
							</template>
						</el-table-column>
					</el-table>

					<div class="pagination-row">
						<el-pagination
							background
							layout="total, sizes, prev, pager, next"
							:total="pagination.total"
							:current-page="pagination.page"
							:page-size="pagination.limit"
							:page-sizes="[10, 20, 50, 100]"
							@current-change="handlePageChange"
							@size-change="handleSizeChange"
						/>
					</div>
				</el-tab-pane>

				<el-tab-pane label="Jobs" name="jobs">
					<div class="document-toolbar">
						<div class="filters">
							<el-input
								v-model="jobSearchForm.file_name"
								clearable
								placeholder="Search file name"
								class="search-input"
								@clear="fetchIngestJobs"
								@keyup.enter="fetchIngestJobs"
							/>
							<el-select v-model="jobSearchForm.status" clearable placeholder="Job Status" class="status-select" @change="fetchIngestJobs">
								<el-option label="Pending" value="pending" />
								<el-option label="Processing" value="processing" />
								<el-option label="Completed" value="completed" />
								<el-option label="Failed" value="failed" />
							</el-select>
							<el-button icon="Search" @click="fetchIngestJobs">Search</el-button>
							<el-button icon="Refresh" @click="refreshJobs">Refresh</el-button>
							<el-tag v-if="isPollingJobList" type="warning" effect="plain">Auto-refreshing</el-tag>
						</div>
					</div>

					<el-table v-loading="jobsLoading" :data="ingestJobs" border class="document-table" empty-text="No ingest jobs found">
						<el-table-column type="index" label="#" width="60" />
						<el-table-column prop="document_file_name" label="File Name" min-width="220" show-overflow-tooltip />
						<el-table-column prop="document_file_type" label="Type" width="100">
							<template #default="{ row }">
								<el-tag size="small" type="info">{{ row.document_file_type || '-' }}</el-tag>
							</template>
						</el-table-column>
						<el-table-column prop="status" label="Status" width="130">
							<template #default="{ row }">
								<el-tag :type="jobStatusMeta(row.status).type">{{ jobStatusMeta(row.status).label }}</el-tag>
							</template>
						</el-table-column>
						<el-table-column prop="create_datetime" label="Created At" width="180" show-overflow-tooltip />
						<el-table-column prop="started_at" label="Started At" width="180" show-overflow-tooltip />
						<el-table-column prop="finished_at" label="Finished At" width="180" show-overflow-tooltip />
						<el-table-column label="Error" min-width="220" show-overflow-tooltip>
							<template #default="{ row }">
								<span :class="{ 'error-text': row.error_message }">{{ row.error_message || '-' }}</span>
							</template>
						</el-table-column>
					</el-table>

					<div class="pagination-row">
						<el-pagination
							background
							layout="total, sizes, prev, pager, next"
							:total="jobPagination.total"
							:current-page="jobPagination.page"
							:page-size="jobPagination.limit"
							:page-sizes="[10, 20, 50, 100]"
							@current-change="handleJobPageChange"
							@size-change="handleJobSizeChange"
						/>
					</div>
				</el-tab-pane>

				<el-tab-pane label="Q&A Pairs" name="qa">
					<div class="qa-panel">
						<div class="qa-toolbar">
							<div class="qa-context">
								<span class="qa-title">Knowledge Base Q&A</span>
								<el-tag v-if="conversationId" type="success" effect="plain">Conversation #{{ conversationId }}</el-tag>
								<el-tag v-else type="info" effect="plain">New conversation</el-tag>
							</div>
							<div class="qa-actions">
								<el-input-number v-model="chatTopK" :min="1" :max="20" controls-position="right" size="small" />
								<el-button icon="RefreshLeft" :disabled="chatLoading" @click="resetConversation">Reset</el-button>
							</div>
						</div>

						<el-alert
							v-if="!kbId"
							title="Open this workspace from a knowledge base card before asking questions."
							type="warning"
							show-icon
							:closable="false"
							class="workspace-alert"
						/>

						<div ref="chatScrollRef" class="chat-thread" v-loading="chatLoading">
							<el-empty v-if="!chatMessages.length" description="Ask a question to search documents and generate a cited answer." />
							<div v-for="message in chatMessages" :key="message.id" class="chat-message" :class="`chat-message-${message.role}`">
								<div class="message-meta">
									<el-tag :type="message.role === 'user' ? 'primary' : 'success'" size="small">
										{{ message.role === 'user' ? 'You' : 'Assistant' }}
									</el-tag>
									<span v-if="message.model" class="muted">{{ message.model }}</span>
								</div>
								<div class="message-bubble">
									{{ message.content }}
								</div>

								<div v-if="message.citations?.length" class="citation-list">
									<el-collapse>
										<el-collapse-item
											v-for="citation in message.citations"
											:key="`${message.id}-${citation.chunk_id}`"
											:name="`${message.id}-${citation.chunk_id}`"
										>
											<template #title>
												<div class="citation-title">
													<span>{{ citation.document_file_name }}</span>
													<el-tag size="small" type="info">Score {{ formatScore(citation.score) }}</el-tag>
												</div>
											</template>
											<div class="citation-meta">
												<span>Chunk #{{ citation.chunk_index ?? '-' }}</span>
												<span>Page {{ citation.page_no ?? '-' }}</span>
												<span>ID {{ citation.chunk_id }}</span>
											</div>
											<div class="citation-content">{{ citation.content }}</div>
										</el-collapse-item>
									</el-collapse>
								</div>
							</div>
						</div>

						<div class="chat-composer">
							<el-input
								v-model="chatQuestion"
								type="textarea"
								:rows="3"
								resize="none"
								placeholder="Ask a question about the documents in this knowledge base"
								:disabled="chatLoading || !kbId"
								@keydown.enter.exact.prevent="askQuestion"
							/>
							<el-button
								type="primary"
								icon="Promotion"
								:loading="chatLoading"
								:disabled="!canAskQuestion"
								@click="askQuestion"
							>
								Send
							</el-button>
						</div>
					</div>
				</el-tab-pane>
				<el-tab-pane label="Settings" name="settings">
					<div class="placeholder-panel">
						<h3>Configuration</h3>
						<p>Update embedding models, chat settings, or metadata.</p>
					</div>
				</el-tab-pane>
			</el-tabs>
		</el-card>

		<el-drawer v-model="statusDrawer.visible" title="Document Status" size="520px">
			<div v-loading="statusDrawer.loading">
				<el-empty v-if="!statusDrawer.jobs.length" description="No ingest jobs found" />
				<el-timeline v-else>
					<el-timeline-item
						v-for="job in statusDrawer.jobs"
						:key="job.id"
						:timestamp="job.create_datetime || job.started_at"
						:type="jobStatusMeta(job.status).timelineType"
					>
						<div class="drawer-item-title">
							<el-tag :type="jobStatusMeta(job.status).type" size="small">{{ jobStatusMeta(job.status).label }}</el-tag>
							<span>Job #{{ job.id }}</span>
						</div>
						<div class="drawer-meta">
							<div>Started: {{ job.started_at || '-' }}</div>
							<div>Finished: {{ job.finished_at || '-' }}</div>
							<div v-if="job.error_message" class="error-text">{{ job.error_message }}</div>
						</div>
					</el-timeline-item>
				</el-timeline>
			</div>
		</el-drawer>

		<el-drawer v-model="versionsDrawer.visible" title="Document Versions" size="560px">
			<el-table v-loading="versionsDrawer.loading" :data="versionsDrawer.versions" border empty-text="No versions found">
				<el-table-column prop="version_no" label="Version" width="110" />
				<el-table-column prop="version_desc" label="Description" min-width="160" show-overflow-tooltip />
				<el-table-column prop="file_path" label="File Path" min-width="220" show-overflow-tooltip />
				<el-table-column prop="create_datetime" label="Created At" width="180" show-overflow-tooltip />
			</el-table>
		</el-drawer>
	</div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import type { UploadProps, UploadRequestOptions } from 'element-plus';
import {
	AskKnowledgeBase,
	DeleteDocument,
	GetDocumentStatus,
	GetDocumentVersions,
	GetDocuments,
	GetIngestJobs,
	UploadDocument,
	type ChatCitation,
	type ChatAskResponse,
} from './api';

interface DocumentRow {
	id: string | number;
	file_name: string;
	file_type: string;
	status: number;
	create_datetime?: string;
}

interface IngestJob {
	id: string | number;
	document?: string | number;
	document_file_name?: string;
	document_file_type?: string;
	knowledge_base?: string | number;
	status: string;
	started_at?: string;
	finished_at?: string;
	error_message?: string;
	create_datetime?: string;
}

interface DocumentVersion {
	id: string | number;
	version_no: string;
	version_desc?: string;
	file_path?: string;
	create_datetime?: string;
}

interface ChatMessage {
	id: string;
	role: 'user' | 'assistant';
	content: string;
	model?: string;
	citations?: ChatCitation[];
}

const route = useRoute();
const router = useRouter();

const kbId = computed(() => {
	return (route.query.id || route.params.id || '') as string | number;
});
const activeTab = ref('documents');
const loading = ref(false);
const jobsLoading = ref(false);
const uploading = ref(false);
const isPollingStatuses = ref(false);
const isPollingJobList = ref(false);
const documents = ref<DocumentRow[]>([]);
const ingestJobs = ref<IngestJob[]>([]);
const chatMessages = ref<ChatMessage[]>([]);
const chatQuestion = ref('');
const chatLoading = ref(false);
const chatTopK = ref(5);
const conversationId = ref<string | number | null>(null);
const chatScrollRef = ref<HTMLElement | null>(null);
const latestJobs = reactive<Record<string | number, IngestJob>>({});
const statusPollTimer = ref<ReturnType<typeof window.setInterval> | null>(null);
const jobPollTimer = ref<ReturnType<typeof window.setInterval> | null>(null);

const searchForm = reactive({
	file_name: '',
	status: '',
});

const jobSearchForm = reactive({
	file_name: '',
	status: '',
});

const pagination = reactive({
	page: 1,
	limit: 10,
	total: 0,
});

const jobPagination = reactive({
	page: 1,
	limit: 10,
	total: 0,
});

const statusDrawer = reactive({
	visible: false,
	loading: false,
	document: null as DocumentRow | null,
	jobs: [] as IngestJob[],
});

const versionsDrawer = reactive({
	visible: false,
	loading: false,
	document: null as DocumentRow | null,
	versions: [] as DocumentVersion[],
});

const canAskQuestion = computed(() => {
	return Boolean(kbId.value && chatQuestion.value.trim() && !chatLoading.value);
});

// dvadmin paginated endpoints return metadata beside `data`; keep the table state in one shape.
const normalizeListResponse = (res: any) => {
	return {
		data: res?.data || [],
		total: Number(res?.total || 0),
		page: Number(res?.page || pagination.page),
		limit: Number(res?.limit || pagination.limit),
	};
};

// Detail actions currently return plain arrays in `data`, but this fallback keeps drawers tolerant.
const normalizeArrayResponse = (res: any) => {
	return Array.isArray(res?.data) ? res.data : Array.isArray(res) ? res : [];
};

const isActiveJob = (job?: IngestJob) => {
	return job?.status === 'pending' || job?.status === 'processing';
};

const hasVisibleActiveJobs = () => {
	return documents.value.some((doc) => isActiveJob(latestJobs[doc.id]));
};

const hasActiveJobListRows = () => {
	return ingestJobs.value.some((job) => isActiveJob(job));
};

const pruneLatestJobs = () => {
	const visibleIds = new Set(documents.value.map((doc) => String(doc.id)));
	Object.keys(latestJobs).forEach((id) => {
		if (!visibleIds.has(String(id))) {
			delete latestJobs[id];
		}
	});
};

const stopStatusPolling = () => {
	if (statusPollTimer.value) {
		window.clearInterval(statusPollTimer.value);
		statusPollTimer.value = null;
	}
	isPollingStatuses.value = false;
};

const stopJobPolling = () => {
	if (jobPollTimer.value) {
		window.clearInterval(jobPollTimer.value);
		jobPollTimer.value = null;
	}
	isPollingJobList.value = false;
};

const syncStatusPolling = () => {
	if (!hasVisibleActiveJobs()) {
		stopStatusPolling();
		return;
	}
	if (statusPollTimer.value) return;

	isPollingStatuses.value = true;
	statusPollTimer.value = window.setInterval(() => {
		refreshActiveStatuses();
	}, 3000);
};

const syncJobPolling = () => {
	if (activeTab.value !== 'jobs' || !hasActiveJobListRows()) {
		stopJobPolling();
		return;
	}
	if (jobPollTimer.value) return;

	isPollingJobList.value = true;
	jobPollTimer.value = window.setInterval(() => {
		fetchIngestJobs({ silent: true });
	}, 3000);
};

const fetchDocuments = async () => {
	if (!kbId.value) {
		documents.value = [];
		pagination.total = 0;
		stopStatusPolling();
		return;
	}

	loading.value = true;
	try {
		const res = await GetDocuments({
			page: pagination.page,
			limit: pagination.limit,
			knowledge_base: kbId.value,
			file_name: searchForm.file_name,
			status: searchForm.status,
		});
		const normalized = normalizeListResponse(res);
		documents.value = normalized.data;
		pruneLatestJobs();
		pagination.total = normalized.total;
		pagination.page = normalized.page;
		pagination.limit = normalized.limit;
		await loadLatestStatuses();
	} catch (error) {
		console.error('Failed to load documents:', error);
		ElMessage.error('Failed to load documents');
	} finally {
		loading.value = false;
	}
};

const fetchIngestJobs = async (options: { silent?: boolean } = {}) => {
	if (!kbId.value) {
		ingestJobs.value = [];
		jobPagination.total = 0;
		stopJobPolling();
		return;
	}

	if (!options.silent) jobsLoading.value = true;
	try {
		const res = await GetIngestJobs({
			page: jobPagination.page,
			limit: jobPagination.limit,
			knowledge_base: kbId.value,
			file_name: jobSearchForm.file_name,
			status: jobSearchForm.status,
		});
		const normalized = normalizeListResponse(res);
		ingestJobs.value = normalized.data;
		jobPagination.total = normalized.total;
		jobPagination.page = normalized.page;
		jobPagination.limit = normalized.limit;
		syncJobPolling();
	} catch (error) {
		console.error('Failed to load ingest jobs:', error);
		ElMessage.error('Failed to load ingest jobs');
	} finally {
		if (!options.silent) jobsLoading.value = false;
	}
};

const loadLatestStatuses = async () => {
	await Promise.all(
		documents.value.map(async (doc) => {
			try {
				const res = await GetDocumentStatus(doc.id);
				const jobs = normalizeArrayResponse(res);
				if (jobs.length) {
					// The backend orders newest jobs first, so the first job summarizes current ingest state.
					latestJobs[doc.id] = jobs[0];
				}
			} catch (error) {
				console.error('Failed to load document status:', error);
			}
		})
	);
	syncStatusPolling();
};

const refreshActiveStatuses = async () => {
	await loadLatestStatuses();
	if (statusDrawer.visible && statusDrawer.document) {
		// Keep the open drawer synchronized with row-level polling for active ingest jobs.
		await loadStatusDrawer(statusDrawer.document);
	}
};

const beforeUpload: UploadProps['beforeUpload'] = (file) => {
	// Mirror backend upload rules so invalid files fail before network transfer.
	const allowed = ['pdf', 'docx', 'md', 'txt'];
	const ext = file.name.split('.').pop()?.toLowerCase();
	if (!ext || !allowed.includes(ext)) {
		ElMessage.error('Only PDF, DOCX, Markdown, and TXT files are supported');
		return false;
	}
	if (file.size > 50 * 1024 * 1024) {
		ElMessage.error('File size cannot exceed 50MB');
		return false;
	}
	return true;
};

const uploadDocument = async (options: UploadRequestOptions) => {
	if (!kbId.value) {
		ElMessage.warning('Select a knowledge base before uploading');
		return;
	}

	uploading.value = true;
	try {
		const formData = new FormData();
		formData.append('file', options.file);
		// The upload endpoint creates Document, DocumentVersion, and IngestJob for this knowledge base.
		formData.append('knowledge_base_id', String(kbId.value));
		await UploadDocument(formData);
		ElMessage.success('Upload created. Parsing will continue in the background.');
		pagination.page = 1;
		await fetchDocuments();
		options.onSuccess?.({}, options.file);
	} catch (error) {
		console.error('Upload failed:', error);
		ElMessage.error('Upload failed');
		options.onError?.(error as Error);
	} finally {
		uploading.value = false;
	}
};

const openStatus = async (row: DocumentRow) => {
	statusDrawer.visible = true;
	statusDrawer.loading = true;
	statusDrawer.document = row;
	statusDrawer.jobs = [];
	await loadStatusDrawer(row);
	statusDrawer.loading = false;
};

const loadStatusDrawer = async (row: DocumentRow) => {
	try {
		const res = await GetDocumentStatus(row.id);
		const jobs = normalizeArrayResponse(res);
		statusDrawer.jobs = jobs;
		if (jobs.length) {
			latestJobs[row.id] = jobs[0];
		}
		syncStatusPolling();
	} catch (error) {
		console.error('Failed to load document status:', error);
		ElMessage.error('Failed to load document status');
	}
};

const openVersions = async (row: DocumentRow) => {
	versionsDrawer.visible = true;
	versionsDrawer.loading = true;
	versionsDrawer.document = row;
	versionsDrawer.versions = [];
	try {
		const res = await GetDocumentVersions(row.id);
		versionsDrawer.versions = normalizeArrayResponse(res);
	} catch (error) {
		console.error('Failed to load document versions:', error);
		ElMessage.error('Failed to load document versions');
	} finally {
		versionsDrawer.loading = false;
	}
};

const deleteDocument = async (row: DocumentRow) => {
	try {
		await DeleteDocument(row.id);
		ElMessage.success('Deleted successfully');
		await fetchDocuments();
	} catch (error) {
		console.error('Delete failed:', error);
		ElMessage.error('Delete failed');
	}
};

const handlePageChange = (page: number) => {
	pagination.page = page;
	fetchDocuments();
};

const handleSizeChange = (limit: number) => {
	pagination.limit = limit;
	pagination.page = 1;
	fetchDocuments();
};

const handleJobPageChange = (page: number) => {
	jobPagination.page = page;
	fetchIngestJobs();
};

const handleJobSizeChange = (limit: number) => {
	jobPagination.limit = limit;
	jobPagination.page = 1;
	fetchIngestJobs();
};

const refreshAll = () => {
	fetchDocuments();
};

const refreshJobs = () => {
	fetchIngestJobs();
};

const scrollChatToBottom = async () => {
	await nextTick();
	if (chatScrollRef.value) {
		chatScrollRef.value.scrollTop = chatScrollRef.value.scrollHeight;
	}
};

const askQuestion = async () => {
	const question = chatQuestion.value.trim();
	if (!kbId.value) {
		ElMessage.warning('Open a knowledge base before asking questions');
		return;
	}
	if (!question) {
		ElMessage.warning('Enter a question first');
		return;
	}

	const localUserMessage: ChatMessage = {
		id: `user-${Date.now()}`,
		role: 'user',
		content: question,
	};
	chatMessages.value.push(localUserMessage);
	chatQuestion.value = '';
	chatLoading.value = true;
	await scrollChatToBottom();

	try {
		const res = await AskKnowledgeBase({
			knowledge_base_id: kbId.value,
			question,
			conversation_id: conversationId.value,
			top_k: chatTopK.value,
		});
		const data = (res?.data || {}) as ChatAskResponse;
		conversationId.value = data.conversation_id || conversationId.value;
		chatMessages.value.push({
			id: `assistant-${data.assistant_message_id || Date.now()}`,
			role: 'assistant',
			content: data.answer || 'No answer returned.',
			model: data.model,
			citations: data.citations || [],
		});
		await scrollChatToBottom();
	} catch (error) {
		console.error('Chat ask failed:', error);
		ElMessage.error('Failed to generate answer');
	} finally {
		chatLoading.value = false;
	}
};

const resetConversation = () => {
	conversationId.value = null;
	chatMessages.value = [];
	chatQuestion.value = '';
};

const formatScore = (score?: number) => {
	if (score === undefined || score === null) return '-';
	return Number(score).toFixed(3);
};

const documentStatusMeta = (status: number) => {
	if (status === 1) return { label: 'Uploaded', type: 'success' };
	if (status === 0) return { label: 'Disabled', type: 'danger' };
	return { label: 'Unknown', type: 'info' };
};

const jobStatusMeta = (status: string) => {
	const meta: Record<string, { label: string; type: string; timelineType: string }> = {
		pending: { label: 'Pending', type: 'info', timelineType: 'info' },
		processing: { label: 'Processing', type: 'warning', timelineType: 'warning' },
		completed: { label: 'Completed', type: 'success', timelineType: 'success' },
		failed: { label: 'Failed', type: 'danger', timelineType: 'danger' },
	};
	return meta[status] || { label: status || 'Unknown', type: 'info', timelineType: 'info' };
};

const goBack = () => {
	router.push('/knowledge_base/portal');
};

onMounted(() => {
	fetchDocuments();
});

watch(kbId, () => {
	stopStatusPolling();
	stopJobPolling();
	resetConversation();
	fetchDocuments();
	if (activeTab.value === 'jobs') {
		fetchIngestJobs();
	}
});

watch(activeTab, (tab) => {
	if (tab === 'jobs') {
		fetchIngestJobs();
	} else {
		stopJobPolling();
	}
});

onUnmounted(() => {
	stopStatusPolling();
	stopJobPolling();
});
</script>

<style scoped>
.knowledge-base-dashboard {
	padding: 20px;
}

.dashboard-header {
	display: flex;
	align-items: center;
	justify-content: space-between;
	margin-bottom: 20px;
}

.header-main {
	display: flex;
	align-items: center;
	gap: 14px;
}

.header-main h2 {
	margin: 0;
	font-size: 22px;
	font-weight: 600;
}

.muted {
	color: #909399;
	font-size: 14px;
}

.workspace-card {
	min-height: 560px;
}

.document-toolbar {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 16px;
	margin-bottom: 16px;
}

.filters {
	display: flex;
	align-items: center;
	gap: 10px;
	flex-wrap: wrap;
}

.search-input {
	width: 260px;
}

.status-select {
	width: 140px;
}

.workspace-alert {
	margin-bottom: 16px;
}

.document-table {
	width: 100%;
}

.job-cell {
	display: flex;
	align-items: center;
	gap: 8px;
	min-width: 0;
}

.error-text {
	color: #f56c6c;
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}

.pagination-row {
	display: flex;
	justify-content: flex-end;
	margin-top: 16px;
}

.placeholder-panel {
	padding: 40px;
	text-align: center;
	color: #909399;
}

.qa-panel {
	display: flex;
	flex-direction: column;
	min-height: 560px;
	gap: 14px;
}

.qa-toolbar,
.chat-composer {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 12px;
}

.qa-context,
.qa-actions {
	display: flex;
	align-items: center;
	gap: 10px;
}

.qa-title {
	font-size: 16px;
	font-weight: 600;
	color: #303133;
}

.chat-thread {
	flex: 1;
	min-height: 360px;
	max-height: 58vh;
	overflow-y: auto;
	border: 1px solid #ebeef5;
	border-radius: 6px;
	background: #f7f8fa;
	padding: 16px;
}

.chat-message {
	display: flex;
	flex-direction: column;
	gap: 8px;
	margin-bottom: 16px;
}

.chat-message-user {
	align-items: flex-end;
}

.chat-message-assistant {
	align-items: flex-start;
}

.message-meta {
	display: flex;
	align-items: center;
	gap: 8px;
}

.message-bubble {
	max-width: min(760px, 82%);
	padding: 12px 14px;
	border-radius: 6px;
	line-height: 1.7;
	white-space: pre-wrap;
	word-break: break-word;
	background: #ffffff;
	border: 1px solid #ebeef5;
	color: #303133;
}

.chat-message-user .message-bubble {
	background: #ecf5ff;
	border-color: #d9ecff;
}

.citation-list {
	width: min(760px, 82%);
}

.citation-title {
	display: flex;
	align-items: center;
	justify-content: space-between;
	width: 100%;
	min-width: 0;
	gap: 10px;
}

.citation-title span:first-child {
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}

.citation-meta {
	display: flex;
	flex-wrap: wrap;
	gap: 10px;
	margin-bottom: 8px;
	color: #909399;
	font-size: 12px;
}

.citation-content {
	max-height: 180px;
	overflow-y: auto;
	line-height: 1.7;
	color: #606266;
	white-space: pre-wrap;
	word-break: break-word;
}

.chat-composer :deep(.el-textarea) {
	flex: 1;
}

.drawer-item-title {
	display: flex;
	align-items: center;
	gap: 8px;
	margin-bottom: 8px;
}

.drawer-meta {
	color: #606266;
	line-height: 1.8;
}

@media (max-width: 768px) {
	.dashboard-header,
	.document-toolbar,
	.qa-toolbar,
	.chat-composer {
		align-items: stretch;
		flex-direction: column;
	}

	.filters,
	.search-input,
	.status-select {
		width: 100%;
	}

	.message-bubble,
	.citation-list {
		max-width: 100%;
		width: 100%;
	}
}
</style>

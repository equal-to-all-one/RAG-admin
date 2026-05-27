import { request } from '/@/utils/service';

// Keep this aligned with docs/api-endpoint-contract.md and the route-alignment OpenSpec change.
export const documentApiPrefix = '/api/documents/';
export const ingestJobApiPrefix = '/api/ingest_jobs/';

export interface DocumentQuery {
	page?: number;
	limit?: number;
	knowledge_base?: string | number;
	file_name?: string;
	status?: string | number;
}

export interface IngestJobQuery {
	page?: number;
	limit?: number;
	knowledge_base?: string | number;
	document?: string | number;
	file_name?: string;
	status?: string;
}

export interface ChatAskPayload {
	knowledge_base_id: string | number;
	question: string;
	conversation_id?: string | number | null;
	top_k?: number;
}

export interface ChatCitation {
	chunk_id: string | number;
	document_id: string | number;
	document_file_name: string;
	knowledge_base_id: string | number;
	content: string;
	page_no?: number | null;
	chunk_index?: number;
	distance?: number;
	score?: number;
}

export interface ChatAskResponse {
	conversation_id: string | number;
	user_message_id: string | number;
	assistant_message_id: string | number;
	answer: string;
	provider: string;
	model: string;
	citations: ChatCitation[];
}

export function GetDocuments(query: DocumentQuery) {
	return request({
		url: documentApiPrefix,
		method: 'get',
		params: query,
	});
}

export function DeleteDocument(id: string | number) {
	return request({
		url: `${documentApiPrefix}${id}/`,
		method: 'delete',
		data: { id },
	});
}

export function UploadDocument(data: FormData) {
	return request({
		url: `${documentApiPrefix}upload/`,
		method: 'post',
		data,
		headers: {
			'Content-Type': 'multipart/form-data',
		},
		// Large PDFs can take longer to transfer even though parsing continues asynchronously.
		timeout: 120000,
	});
}

export function GetDocumentStatus(id: string | number) {
	return request({
		url: `${documentApiPrefix}${id}/status/`,
		method: 'get',
	});
}

export function GetDocumentVersions(id: string | number) {
	return request({
		url: `${documentApiPrefix}${id}/versions/`,
		method: 'get',
	});
}

export function GetIngestJobs(query: IngestJobQuery) {
	return request({
		url: ingestJobApiPrefix,
		method: 'get',
		params: query,
	});
}

export function AskKnowledgeBase(data: ChatAskPayload) {
	return request({
		url: '/api/chat/ask/',
		method: 'post',
		data,
		// Qwen generation can take longer than normal CRUD requests.
		timeout: 120000,
	});
}

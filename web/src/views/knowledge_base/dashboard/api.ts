import { request } from '/@/utils/service';

// Keep this aligned with docs/api-endpoint-contract.md and the route-alignment OpenSpec change.
export const documentApiPrefix = '/api/documents/';

export interface DocumentQuery {
	page?: number;
	limit?: number;
	knowledge_base?: string | number;
	file_name?: string;
	status?: string | number;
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

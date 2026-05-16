import { request } from '/@/utils/service';
import { PageQuery, AddReq, DelReq, EditReq, InfoReq } from '@fast-crud/fast-crud';

export const apiPrefix = '/api/knowledge_base/';

export function GetList(query: PageQuery | any) {
  return request({
    url: apiPrefix,
    method: 'get',
    params: query,
  });
}

export function GetObj(id: InfoReq | string | number) {
  return request({
    url: apiPrefix + id + '/',
    method: 'get',
  });
}

export function AddObj(obj: AddReq | any) {
  return request({
    url: apiPrefix,
    method: 'post',
    data: obj,
  });
}

export function UpdateObj(obj: EditReq | any) {
  return request({
    url: apiPrefix + obj.id + '/',
    method: 'put',
    data: obj,
  });
}

export function DelObj(id: DelReq | string | number) {
  return request({
    url: apiPrefix + id + '/',
    method: 'delete',
    data: { id },
  });
}

// Frontend Enum Dictionaries for Knowledge Base
export const VisibilityMapping: Record<number, { label: string, color: string }> = {
  0: { label: 'Private', color: 'info' },
  1: { label: 'Public', color: 'success' }
};

export const StatusMapping: Record<number, { label: string, color: string }> = {
  0: { label: 'Disabled', color: 'danger' },
  1: { label: 'Active', color: 'primary' }
};

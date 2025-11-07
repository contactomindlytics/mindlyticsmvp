import { get } from '../lib/api'

export async function calendarToday(page = 1, pageSize = 10) {
  return get<{ items: any[]; next_page?: number; prev_page?: number }>(
    `/signals/calendar/today`,
    { page, page_size: pageSize }
  )
}

export async function driveRecent(project_id?: string, page = 1, pageSize = 10) {
  const query = { page, page_size: pageSize, ...(project_id ? { project_id } : {}) }
  return get<{ items: any[]; next_page?: number; prev_page?: number }>(
    `/signals/drive/recent`,
    query
  )
}

export async function gmailThreadsRecent(page = 1, pageSize = 10) {
  return get<{ items: any[]; next_page?: number; prev_page?: number }>(
    `/signals/gmail/threads/recent`,
    { page, page_size: pageSize }
  )
}
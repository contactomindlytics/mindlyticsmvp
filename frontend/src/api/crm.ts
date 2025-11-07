import { get } from '../lib/api'

export type CRMProject = Record<string, any>
export type CRMTask = Record<string, any>

export async function getProject(external_id: string) {
  return get<CRMProject>(`/crm/projects/${encodeURIComponent(external_id)}`)
}

export async function listTasks(project_external_id: string) {
  return get<{ items: CRMTask[] }>(
    '/crm/tasks',
    { project: project_external_id }
  )
}
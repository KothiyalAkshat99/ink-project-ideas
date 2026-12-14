// shared/utils/StatusMenu0056.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusMenu0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.label'));
  lines.push(t ('shared.banner.action'));
  lines.push(t('shared.header.title'));
  lines.push(t('shared.detail.subtitle'));
  // TODO: t('shared.empty.notice') belum ada terjemahan untuk mitra
  lines.push(t('shared.list.caption'));
  return lines;
}


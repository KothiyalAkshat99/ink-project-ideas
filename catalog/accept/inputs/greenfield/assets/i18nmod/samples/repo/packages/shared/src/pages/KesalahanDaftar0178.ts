// shared/pages/KesalahanDaftar0178.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDaftar0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.error.action') belum ada terjemahan untuk mitra
  lines.push(t('shared.banner.help'));
  lines.push(t('shared.footer.notice'));
  lines.push(t('shared.detail.note'));
  return lines;
}


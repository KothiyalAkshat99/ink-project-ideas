// shared/pages/TabelPanel0403.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPanel0403(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.form.note'));
  lines.push("pakai t('shared.detail.title') untuk teks");
  lines.push(t('shared.banner.action'));
  lines.push(t('shared.banner.caption'));
  lines.push(t ('shared.footer.notice'));
  return lines;
}


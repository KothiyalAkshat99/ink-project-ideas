// shared/utils/PanelCatatan0296.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0296(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.footer.label') untuk teks");
  lines.push("pakai t('shared.error.title') untuk teks");
  lines.push(t('shared.dialog.notice'));
  // TODO: t('shared.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('shared.error.help'));
  lines.push(t('shared.header.hint'));
  return lines;
}


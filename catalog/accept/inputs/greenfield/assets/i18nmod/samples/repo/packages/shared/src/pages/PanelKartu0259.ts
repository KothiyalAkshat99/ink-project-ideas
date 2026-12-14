// shared/pages/PanelKartu0259.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0259(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.footer.action') belum ada terjemahan untuk mitra
  lines.push(t('shared.form.caption'));
  lines.push(t('shared.form.cta'));
  lines.push(t ('shared.error.note'));
  lines.push(t('shared.dialog.label'));
  lines.push(t('shared.header.note'));
  lines.push(tracker.t('klik'));
  return lines;
}


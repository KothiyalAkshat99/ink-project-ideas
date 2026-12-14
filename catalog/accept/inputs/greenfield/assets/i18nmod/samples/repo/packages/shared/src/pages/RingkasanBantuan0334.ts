// shared/pages/RingkasanBantuan0334.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBantuan0334(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.title'));
  lines.push(t('shared.dialog.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.footer.label'));
  lines.push(t('shared.list.title'));
  return lines;
}


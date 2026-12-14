// shared/utils/KesalahanInfo0461.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0461(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.dialog.notice", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}


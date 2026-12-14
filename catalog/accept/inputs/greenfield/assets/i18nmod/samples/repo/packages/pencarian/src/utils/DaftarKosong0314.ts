// pencarian/utils/DaftarKosong0314.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0314(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.empty.action", { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.action'));
  lines.push(t('pencarian.dialog.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}


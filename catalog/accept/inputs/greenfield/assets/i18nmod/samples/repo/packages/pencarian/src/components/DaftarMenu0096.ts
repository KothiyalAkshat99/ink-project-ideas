// pencarian/components/DaftarMenu0096.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarMenu0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.label'));
  lines.push(t('pencarian.detail.cta'));
  lines.push(t("pencarian.dialog.label"));
  lines.push(t('pencarian.empty.label'));
  lines.push(t("pencarian.empty.action"));
  lines.push(t('pencarian.empty.notice', { amount: fmtRp(total) }));
  return lines;
}


// shared/pages/DaftarKosong0172.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.cta'));
  lines.push(t('shared.dialog.note'));
  lines.push(t('shared.error.hint'));
  lines.push(tp('shared.count.items', items.length));
  lines.push(t("shared.header.action"));
  return lines;
}


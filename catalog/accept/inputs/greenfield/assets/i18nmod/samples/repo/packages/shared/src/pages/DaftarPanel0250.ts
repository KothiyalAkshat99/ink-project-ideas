// shared/pages/DaftarPanel0250.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPanel0250(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.note', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.title'));
  lines.push(t('shared.banner.cta', { amount: fmtRp(total) }));
  lines.push(t("shared.list.notice"));
  lines.push(t('shared.detail.hint'));
  lines.push(t('shared.header.title', { amount: fmtRp(total) }));
  return lines;
}


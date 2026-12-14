// ulasan/pages/TabelStatus0139.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelStatus0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.help'));
  lines.push(t("ulasan.header.note"));
  lines.push(t('ulasan.empty.cta'));
  lines.push(t("ulasan.footer.notice"));
  return lines;
}


// ulasan/pages/DaftarTombol0250.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0250(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.cta'));
  lines.push(t ('ulasan.list.help'));
  lines.push(t('ulasan.empty.notice'));
  // TODO: t('ulasan.form.cta') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.banner.cta'));
  lines.push(t('ulasan.list.cta'));
  lines.push(t("ulasan.footer.title"));
  return lines;
}


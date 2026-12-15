// pencarian/utils/TombolPanel0005.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0005(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pencarian.footer.subtitle'));
  lines.push(t('pencarian.empty.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.banner.subtitle') untuk teks");
  lines.push(t('pencarian.list.action'));
  lines.push(t("pencarian.empty.title"));
  lines.push(t("pencarian.form.note", { amount: fmtRp(total) }));
  return lines;
}


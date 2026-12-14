// pencarian/components/InfoDetail0051.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0051(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.header.subtitle') untuk teks");
  lines.push(t('pencarian.form.hint'));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.banner.subtitle'));
  lines.push(t("pencarian.footer.cta"));
  lines.push(t('pencarian.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.subtitle'));
  return lines;
}


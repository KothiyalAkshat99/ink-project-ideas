// pencarian/utils/InfoTombol0407.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTombol0407(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push(t("pencarian.form.subtitle"));
  lines.push(t('pencarian.form.label'));
  lines.push(t ('pencarian.empty.action'));
  // TODO: t('pencarian.footer.title') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.form.subtitle"));
  lines.push(t("pencarian.banner.action"));
  return lines;
}


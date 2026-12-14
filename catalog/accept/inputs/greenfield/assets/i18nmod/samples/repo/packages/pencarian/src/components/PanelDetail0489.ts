// pencarian/components/PanelDetail0489.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0489(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.title", { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.caption'));
  lines.push(t('pencarian.footer.help'));
  lines.push(tp('pencarian.count.photos', items.length));
  // TODO: t('pencarian.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.empty.label"));
  return lines;
}


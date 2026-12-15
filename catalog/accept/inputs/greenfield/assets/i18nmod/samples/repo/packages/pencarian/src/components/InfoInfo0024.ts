// pencarian/components/InfoInfo0024.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.dialog.notice"));
  lines.push(t('pencarian.empty.cta'));
  lines.push(t("pencarian.footer.hint"));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t('pencarian.footer.subtitle'));
  lines.push(t('pencarian.empty.hint'));
  return lines;
}


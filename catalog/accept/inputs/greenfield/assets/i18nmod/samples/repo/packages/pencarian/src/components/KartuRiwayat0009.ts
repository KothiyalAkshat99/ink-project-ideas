// pencarian/components/KartuRiwayat0009.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.hint"));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(t('pencarian.footer.hint'));
  lines.push(t('pencarian.banner.subtitle'));
  lines.push(t("pencarian.header.hint", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.error.note'));
  return lines;
}


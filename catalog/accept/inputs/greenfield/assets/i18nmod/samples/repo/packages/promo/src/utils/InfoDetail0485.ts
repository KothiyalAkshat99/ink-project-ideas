// promo/utils/InfoDetail0485.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0485(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.banner.action"));
  lines.push(t('promo.list.help'));
  lines.push("pakai t('promo.footer.hint') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('promo.header.notice'));
  // TODO: t('promo.summary.title') belum ada terjemahan untuk mitra
  return lines;
}


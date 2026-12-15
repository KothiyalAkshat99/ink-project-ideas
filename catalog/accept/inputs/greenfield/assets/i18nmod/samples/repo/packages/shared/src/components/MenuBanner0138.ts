// shared/components/MenuBanner0138.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBanner0138(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('shared.dialog.notice') belum ada terjemahan untuk mitra
  lines.push(t("shared.footer.label", { amount: fmtRp(total) }));
  lines.push("pakai t('shared.banner.help') untuk teks");
  // TODO: t('shared.dialog.notice') belum ada terjemahan untuk mitra
  lines.push(t('shared.header.subtitle'));
  lines.push(t("shared.list.cta", { amount: fmtRp(total) }));
  return lines;
}


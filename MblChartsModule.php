<?php

/**
 * MBL Charts for webtrees — a modern interactive family tree with Tree and Timeline views.
 *
 * Copyright (C) 2026 Ardorix
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 */

declare(strict_types=1);

namespace MblCharts;

use Fisharebest\Webtrees\Age;
use Fisharebest\Webtrees\Auth;
use Fisharebest\Webtrees\Contracts\UserInterface;
use Fisharebest\Webtrees\Date;
use Fisharebest\Webtrees\DB;
use Fisharebest\Webtrees\Elements\PedigreeLinkageType;
use Fisharebest\Webtrees\Fact;
use Fisharebest\Webtrees\Family;
use Fisharebest\Webtrees\Gedcom;
use Fisharebest\Webtrees\Http\Exceptions\HttpAccessDeniedException;
use Fisharebest\Webtrees\Http\RequestHandlers\AddChildToFamilyPage;
use Fisharebest\Webtrees\Http\RequestHandlers\AddNewFact;
use Fisharebest\Webtrees\Http\RequestHandlers\AddParentToIndividualPage;
use Fisharebest\Webtrees\Http\RequestHandlers\AddSpouseToIndividualPage;
use Fisharebest\Webtrees\I18N;
use Fisharebest\Webtrees\Individual;
use Fisharebest\Webtrees\Menu;
use Fisharebest\Webtrees\Module\AbstractModule;
use Fisharebest\Webtrees\Module\ModuleChartInterface;
use Fisharebest\Webtrees\Module\ModuleChartTrait;
use Fisharebest\Webtrees\Module\ModuleCustomInterface;
use Fisharebest\Webtrees\Module\ModuleCustomTrait;
use Fisharebest\Webtrees\Module\ModuleGlobalInterface;
use Fisharebest\Webtrees\Module\ModuleGlobalTrait;
use Fisharebest\Webtrees\Module\ModuleTabInterface;
use Fisharebest\Webtrees\Module\ModuleTabTrait;
use Fisharebest\Webtrees\Module\RelationshipsChartModule;
use Fisharebest\Webtrees\GedcomRecord;
use Fisharebest\Webtrees\Place;
use Fisharebest\Webtrees\Registry;
use Fisharebest\Webtrees\Services\ModuleService;
use Fisharebest\Webtrees\Services\RelationshipService;
use Fisharebest\Webtrees\Services\SearchService;
use Fisharebest\Webtrees\Tree;
use Fisharebest\Webtrees\Validator;
use Fisharebest\Webtrees\View;
use Psr\Http\Message\ResponseInterface;
use Psr\Http\Message\ServerRequestInterface;

class MblChartsModule extends AbstractModule implements ModuleCustomInterface, ModuleChartInterface, ModuleTabInterface, ModuleGlobalInterface
{
    use ModuleCustomTrait;
    use ModuleChartTrait;
    use ModuleTabTrait;
    use ModuleGlobalTrait;

    public const VERSION = '0.23.1-rc.3';

    // Names people see. “MBL” are the initials of the author’s father, in whose memory this is made.
    private const BRAND      = 'MBL Charts';
    private const CHART_NAME = 'MBL Charts';
    private const TAB_NAME   = 'MBL Charts';

    // The project's home. webtrees links to it from the Control panel and tells administrators when a new version is out.
    private const GITHUB_URL = 'https://github.com/Ardorix/webtrees-mbl-charts';

    private const MAX_UP   = 8;
    private const MAX_DOWN = 6;

    // Size of the thumbnails shown on the cards and in the profile panel.
    private const CARD_IMG  = 160;
    private const PANEL_IMG = 360;

    public function title(): string
    {
        return self::BRAND;
    }

    public function description(): string
    {
        return self::CHART_NAME . ' — ' . I18N::translate('An interactive family tree with pan, zoom and quick profiles.');
    }

    public function customModuleAuthorName(): string
    {
        return 'Ardorix';
    }

    public function customModuleVersion(): string
    {
        return self::VERSION;
    }

    public function customModuleSupportUrl(): string
    {
        return self::GITHUB_URL;
    }

    public function customModuleLatestVersionUrl(): string
    {
        // latest-version.txt on GitHub's main branch, as a raw file.
        return self::GITHUB_URL === '' ? '' : str_replace('https://github.com/', 'https://raw.githubusercontent.com/', self::GITHUB_URL) . '/main/latest-version.txt';
    }

    public function resourcesFolder(): string
    {
        return __DIR__ . '/resources/';
    }

    public function boot(): void
    {
        View::registerNamespace($this->name(), $this->resourcesFolder() . 'views/');
    }

    /* ------------------------------------------------------------------
     * Chart menu integration
     * ------------------------------------------------------------------ */

    // menu-chart-tree gives themes that don't know our icon the tree icon; headContent() draws
    // ours in the themes that show pictures in their menus.
    public function chartMenuClass(): string
    {
        return 'menu-chart-tree menu-chart-mbl';
    }

    /**
     * Our own picture in the Charts menu (a small MBL tree: two parents above the gold center
     * card), at the size each built-in theme draws its menu icons. Minimal and F.A.B. show no
     * pictures in their menus, so neither do we there.
     */
    public function headContent(): string
    {
        $svg = (string) file_get_contents($this->resourcesFolder() . 'images/menu-icon.svg');
        $css = '';
        foreach (['webtrees' => 24, 'clouds' => 22, 'colors' => 20, 'xenea' => 22] as $theme => $px) {
            $img  = str_replace('width="24" height="24"', 'width="' . $px . '" height="' . $px . '"', $svg);
            $css .= '.wt-theme-' . $theme . ' .menu-chart-mbl::before{content:url("data:image/svg+xml;base64,' . base64_encode($img) . '")}';
        }

        return '<style>' . $css . '</style>';
    }

    public function chartMenu(Individual $individual): Menu
    {
        return new Menu(self::CHART_NAME, $this->chartUrl($individual), $this->chartMenuClass(), $this->chartUrlAttributes());
    }

    public function chartBoxMenu(Individual $individual): ?Menu
    {
        return $this->chartMenu($individual);
    }

    public function chartTitle(Individual $individual): string
    {
        return self::CHART_NAME . ': ' . $individual->fullName();
    }

    /**
     * @param array<bool|int|string|array<string>|null> $parameters
     */
    public function chartUrl(Individual $individual, array $parameters = []): string
    {
        return route('module', [
            'module' => $this->name(),
            'action' => 'Chart',
            'tree'   => $individual->tree()->name(),
            'xref'   => $individual->xref(),
        ] + $parameters);
    }

    /* ------------------------------------------------------------------
     * Page
     * ------------------------------------------------------------------ */

    public function getChartAction(ServerRequestInterface $request): ResponseInterface
    {
        $tree = Validator::attributes($request)->tree();
        $user = Validator::attributes($request)->user();
        $xref = Validator::queryParams($request)->isXref()->string('xref', '');
        $view = Validator::queryParams($request)->isInArray(['tree', 'timeline'])->string('view', '');

        Auth::checkComponentAccess($this, ModuleChartInterface::class, $tree, $user);

        $individual = $xref === '' ? $tree->significantIndividual($user) : Registry::individualFactory()->make($xref, $tree);
        $individual = Auth::checkIndividualAccess($individual, false, true);

        return $this->viewResponse($this->name() . '::page', [
            'title'  => $this->chartTitle($individual),
            'tree'   => $tree,
            'config' => $this->config($individual, false) + ($view !== '' ? ['view' => $view] : []),
            'css'    => $this->assetUrl('css/tree.css'),
            'js'     => $this->assetUrl('js/tree.js'),
            'tl'     => $this->assetUrl('js/timeline.js'),
            'ev'     => $this->assetUrl('js/world-events.js'),
        ]);
    }

    /**
     * Settings passed to the JavaScript.
     *
     * @return array<string,mixed>
     */
    private function config(Individual $individual, bool $embed): array
    {
        $tree = $individual->tree();
        $base = ['module' => $this->name(), 'tree' => $tree->name()];

        return [
            'embed'      => $embed,
            'root'       => $individual->xref(),
            'tree'       => $tree->name(),
            'treeTitle'  => $tree->title(),
            'dataUrl'    => route('module', $base + ['action' => 'Data']),
            'personUrl'  => route('module', $base + ['action' => 'Person']),
            'searchUrl'  => route('module', $base + ['action' => 'Search']),
            'relUrl'     => route('module', $base + ['action' => 'Relationship']),
            'guideUrl'   => $this->assetUrl($this->britishEnglish() ? 'docs/guide-en-GB.html' : 'docs/guide.html'),
            'british'    => $this->britishEnglish(),
            'version'    => self::VERSION,
            'me'         => $this->myXref($tree),
            'start'      => $this->startXref($tree),
            'chartUrl'   => route('module', $base + ['action' => 'Chart']),
            'canEdit'    => Auth::isEditor($tree),
            'showPhotos' => $tree->getPreference('SHOW_HIGHLIGHT_IMAGES') === '1',
            'silhouette' => $tree->getPreference('USE_SILHOUETTE') === '1',
            'up'         => 4,
            'down'       => 2,
            'i18n'       => $this->strings(),
        ];
    }

    /* ------------------------------------------------------------------
     * Tab on the individual page
     * ------------------------------------------------------------------ */

    public function tabTitle(): string
    {
        return self::TAB_NAME;
    }

    public function defaultTabOrder(): int
    {
        return 8;
    }

    public function getTabContent(Individual $individual): string
    {
        $config = $this->config($individual, true) + ['up' => 2, 'down' => 1];
        $config['up']   = 2;
        $config['down'] = 1;

        return view($this->name() . '::tab', [
            'config' => $config,
            'css'    => $this->assetUrl('css/tree.css'),
            'js'     => $this->assetUrl('js/tree.js'),
        ]);
    }

    public function hasTabContent(Individual $individual): bool
    {
        return $individual->facts(['FAMC', 'FAMS'])->isNotEmpty();
    }

    public function isGrayedOut(Individual $individual): bool
    {
        return false;
    }

    // Rendered with the page, so the tree's script and styles are included once.
    public function canLoadAjax(): bool
    {
        return false;
    }

    /**
     * The data may be used by the chart page or by the tab: allow either.
     */
    private function checkAccess(Tree $tree, UserInterface $user): void
    {
        try {
            Auth::checkComponentAccess($this, ModuleChartInterface::class, $tree, $user);
        } catch (HttpAccessDeniedException $ex) {
            Auth::checkComponentAccess($this, ModuleTabInterface::class, $tree, $user);
        }
    }

    /* ------------------------------------------------------------------
     * JSON: the graph around one person
     * ------------------------------------------------------------------ */

    public function getDataAction(ServerRequestInterface $request): ResponseInterface
    {
        $tree = Validator::attributes($request)->tree();
        $user = Validator::attributes($request)->user();
        $xref = Validator::queryParams($request)->isXref()->string('xref');
        $up   = Validator::queryParams($request)->isBetween(0, self::MAX_UP)->integer('up', 4);
        $down = Validator::queryParams($request)->isBetween(0, self::MAX_DOWN)->integer('down', 2);
        $sibs = Validator::queryParams($request)->boolean('siblings', true);
        $famc = Validator::queryParams($request)->isXref()->string('famc', '');

        $this->checkAccess($tree, $user);
        $root = Auth::checkIndividualAccess(Registry::individualFactory()->make($xref, $tree), false, true);

        $graph = new Graph();

        $this->collectAncestors($graph, $root, $up, $famc);
        $this->collectDescendants($graph, $root, $down);

        // Brothers and sisters, with their own spouses and children (one level).
        if ($sibs) {
            foreach ($root->childFamilies() as $family) {
                foreach ($family->children() as $child) {
                    if ($child !== $root) {
                        $this->collectDescendants($graph, $child, min(1, $down));
                    }
                }
            }
        }

        $people = [];
        foreach ($graph->people as $individual) {
            $people[$individual->xref()] = $this->personJson($individual, false);
        }

        $families = [];
        foreach ($graph->families as $family) {
            $families[$family->xref()] = $this->familyJson($family);
        }

        return response([
            'root'     => $root->xref(),
            'people'   => $people,
            'families' => $families,
        ]);
    }

    private function collectAncestors(Graph $graph, Individual $individual, int $generations, string $famc = ''): void
    {
        $graph->addPerson($individual);

        if ($generations <= 0) {
            return;
        }

        $family = $this->parentFamily($individual, $famc);

        if ($family instanceof Family) {
            $graph->addFamily($family);

            foreach ($family->spouses() as $parent) {
                $this->collectAncestors($graph, $parent, $generations - 1);
            }
        }
    }

    private function collectDescendants(Graph $graph, Individual $individual, int $generations): void
    {
        $graph->addPerson($individual);

        if ($generations <= 0) {
            return;
        }

        foreach ($individual->spouseFamilies() as $family) {
            $graph->addFamily($family);

            foreach ($family->spouses() as $spouse) {
                $graph->addPerson($spouse);
            }

            foreach ($family->children() as $child) {
                $this->collectDescendants($graph, $child, $generations - 1);
            }
        }
    }

    /* ------------------------------------------------------------------
     * JSON: details for the profile panel
     * ------------------------------------------------------------------ */

    public function getPersonAction(ServerRequestInterface $request): ResponseInterface
    {
        $tree = Validator::attributes($request)->tree();
        $user = Validator::attributes($request)->user();
        $xref = Validator::queryParams($request)->isXref()->string('xref');

        $this->checkAccess($tree, $user);
        $individual = Auth::checkIndividualAccess(Registry::individualFactory()->make($xref, $tree), false, true);

        $data = $this->personJson($individual, true);

        // Links to the other charts for this person (as in webtrees' chart boxes).
        $data['charts'] = Registry::container()->get(ModuleService::class)
            ->findByComponent(ModuleChartInterface::class, $tree, $user)
            ->filter(fn (ModuleChartInterface $module): bool => $module !== $this && !$module instanceof RelationshipsChartModule)
            ->map(static fn (ModuleChartInterface $module): ?Menu => $module->chartBoxMenu($individual))
            ->filter()
            ->map(fn (Menu $menu): array => ['title' => trim($this->plain($menu->getLabel())), 'url' => $menu->getLink()])
            ->values()
            ->all();

        $brief = fn (Individual $i): array => $this->personJson($i, false);

        $data['parents']  = [];
        $data['siblings'] = [];
        $data['parentFamilies'] = [];
        $links = $individual->canShow() ? $this->parentLinks($individual) : [];
        foreach ($individual->childFamilies() as $family) {
            $data['parentFamilies'][] = [
                'family'  => $family->xref(),
                'label'   => $links[$family->xref()]['label'] ?? '',
                'type'    => $links[$family->xref()]['type'] ?? '',
                'parents' => $family->spouses()->map($brief)->values()->all(),
            ];
            foreach ($family->spouses() as $parent) {
                $data['parents'][] = $brief($parent);
            }
            foreach ($family->children() as $child) {
                if ($child !== $individual) {
                    $data['siblings'][] = $brief($child);
                }
            }
        }

        $data['spouses'] = [];
        foreach ($individual->spouseFamilies() as $family) {
            $spouse = $family->spouse($individual);
            $data['spouses'][] = [
                'family'   => $family->xref(),
                'person'   => $spouse instanceof Individual ? $brief($spouse) : null,
                'marriage' => $family->canShow() ? $this->eventJson($family->getMarriageDate(), $family->getMarriagePlace()) : null,
                'children' => $family->children()->map($brief)->values()->all(),
                'addChild' => $family->canEdit() ? route(AddChildToFamilyPage::class, ['tree' => $tree->name(), 'xref' => $family->xref(), 'sex' => 'U']) : '',
            ];
        }

        // A short timeline of the main events.
        $data['events'] = [];
        if ($individual->canShow()) {
            $tags = array_values(array_unique(array_merge(
                ['BIRT', 'CHR', 'BAPM', 'MARR', 'RESI', 'OCCU', 'IMMI', 'EMIG', 'NATU', 'CENS', 'DEAT', 'BURI', 'CREM'],
                $this->chartBoxTags($tree)
            )));
            foreach ($individual->facts($tags, true) as $fact) {
                $date  = $fact->date();
                $place = $fact->place();
                $value = trim($this->plain($fact->value()));
                if (str_starts_with($value, '@')) {
                    $value = '';
                }
                $tag = substr((string) strrchr(':' . $fact->tag(), ':'), 1); // “INDI:BIRT” → “BIRT”
                $data['events'][] = [
                    'tag'   => $tag,
                    'label' => $this->plain($fact->label()),
                    'date'  => $date->isOK() ? $this->plain($date->display($tree)) : '',
                    'year'  => $date->isOK() ? $date->minimumDate()->year() : null,
                    'place' => $place->gedcomName() !== '' ? $this->plain($place->shortName()) : '',
                    'value' => $value,
                    'ages'  => in_array($tag, Gedcom::BIRTH_EVENTS, true) ? $this->parentsAge($individual, $date) : [],
                ];
            }
        }

        // How this person is related to the signed-in user, worked out straight away.
        $me = $this->myXref($tree);
        if ($me !== '' && $me !== $individual->xref()) {
            [$data['relToMe'], $data['relSide']] = $this->tidyRelationship($this->relationshipName($tree, $me, $individual->xref()));
        }

        if ($individual->canEdit()) {
            $data['addSpouse'] = route(AddSpouseToIndividualPage::class, ['tree' => $tree->name(), 'xref' => $individual->xref()]);

            // “Add an event”: each choice opens webtrees' own add-event form for this person.
            // MBL Charts never edits records itself, so webtrees' rules, approvals and change log apply.
            $data['addEvents'] = [];
            foreach (['BAPM', 'OCCU', 'RESI', 'CENS', 'EMIG', 'IMMI', 'BURI'] as $tag) {
                $data['addEvents'][] = [
                    'label' => $this->plain(Registry::elementFactory()->make('INDI:' . $tag)->label()),
                    'url'   => route(AddNewFact::class, ['tree' => $tree->name(), 'xref' => $individual->xref(), 'fact' => $tag]),
                ];
            }
            $data['addEventsMore'] = $individual->url();
        }

        return response($data);
    }

    /* ------------------------------------------------------------------
     * JSON: name search for the "find a person" box
     * ------------------------------------------------------------------ */

    public function getSearchAction(ServerRequestInterface $request): ResponseInterface
    {
        $tree  = Validator::attributes($request)->tree();
        $user  = Validator::attributes($request)->user();
        $query = trim(Validator::queryParams($request)->string('q', ''));

        $this->checkAccess($tree, $user);

        if (mb_strlen($query) < 2) {
            return response([]);
        }

        $search_service = Registry::container()->get(SearchService::class);
        $terms          = preg_split('/\s+/', $query) ?: [];

        $results = $search_service->searchIndividualNames([$tree], $terms, 0, 40)
            ->filter(static fn (Individual $i): bool => $i->canShowName())
            ->unique(static fn (Individual $i): string => $i->xref())
            ->take(15)
            ->map(fn (Individual $i): array => $this->personJson($i, false))
            ->values()
            ->all();

        return response($results);
    }

    /* ------------------------------------------------------------------
     * Serialisation helpers
     * ------------------------------------------------------------------ */

    /**
     * @return array<string,mixed>
     */
    private function personJson(Individual $individual, bool $detailed): array
    {
        $tree      = $individual->tree();
        $show_name = $individual->canShowName();
        $show      = $individual->canShow();

        $given   = I18N::translate('Private');
        $surname = '';
        if ($show_name) {
            $names   = $individual->getAllNames();
            $name    = $names[$individual->getPrimaryName()] ?? [];
            $given   = $this->cleanName((string) ($name['givn'] ?? ''));
            $surname = $this->cleanName((string) ($name['surname'] ?? ''));
            if ($given === '' && $surname === '') {
                $given = $this->nameText($individual);
            }
        }

        $birth = $show ? $this->eventJson($individual->getBirthDate(), $individual->getBirthPlace()) : null;
        if ($birth !== null) {
            $birth['ages'] = $this->parentsAge($individual, $individual->getBirthDate());
        }
        $death = $show ? $this->eventJson($individual->getDeathDate(), $individual->getDeathPlace()) : null;
        // Whether someone is alive is exactly what privacy protects, so a private person is
        // neither “Living” nor “Deceased” here.
        $dead  = $show ? $individual->isDead() : null;

        $photo = '';
        if ($show && $tree->getPreference('SHOW_HIGHLIGHT_IMAGES') === '1') {
            $media = $individual->findHighlightedMediaFile();
            if ($media !== null && $media->isImage() && $media->media()->canShow()) {
                $size  = $detailed ? self::PANEL_IMG : self::CARD_IMG;
                $photo = $media->imageUrl($size, $size, 'crop');
            }
        }

        $data = [
            'id'       => $individual->xref(),
            'name'     => $show_name ? $this->nameText($individual) : I18N::translate('Private'),
            'given'    => $given,
            // The given names with the nickname, for “Nicknames on cards”; only when they differ.
            'givenNick' => $show_name && ($nick = $this->withNicknames($given, $individual)) !== $given ? $nick : '',
            'surname'  => $surname,
            'sex'      => $individual->sex(),
            'dead'     => $dead,
            'private'  => !$show,
            'lifespan' => $show ? $this->lifespan($birth, $death, (bool) $dead, $show, $individual) : '',
            'extra'    => $show ? $this->extraLine($individual, $birth) : null,
            'facts'    => $show ? $this->chartFacts($individual) : [],
            'ageDeath' => $show ? $this->ageAtDeath($individual) : null,
            'ageAbout' => $show && $this->ageIsApproximate($individual),
            'birth'    => $birth,
            'death'    => $death,
            'photo'    => $photo,
            'url'      => $individual->url(),
            'famc'     => $individual->childFamilies()->map(static fn (Family $f): string => $f->xref())->values()->all(),
            // Which family is the birth one (adoption, fostering) is private too.
            'birthFam' => $show ? (($pf = $this->parentFamily($individual)) instanceof Family ? $pf->xref() : null)
                                : (($pf = $individual->childFamilies()->first()) instanceof Family ? $pf->xref() : null),
            'famcType' => $show && $individual->childFamilies()->count() > 1 ? $this->parentLinks($individual) : (object) [],
            'fams'     => $individual->spouseFamilies()->map(static fn (Family $f): string => $f->xref())->values()->all(),
            // Marriages with a spouse this visitor may see. A family with only children in it
            // (no partner recorded, or one the privacy settings hide) is not a marriage to show.
            'nsp'      => $show ? $individual->spouseFamilies()->filter(static fn (Family $f): bool => $f->spouse($individual) instanceof Individual)->count() : 0,
            'kids'     => $individual->spouseFamilies()->sum(static fn (Family $f): int => $f->children()->count()),
            // Brothers and sisters in the same family the chart uses, so the count is known
            // even before that family itself has been loaded. webtrees' own children() applies
            // its "Show private relationships" rule, so this counts exactly the brothers and
            // sisters webtrees' family page lists, private people included or not, as it does.
            'sibs'     => ($sf = $show ? $this->parentFamily($individual) : $individual->childFamilies()->first()) instanceof Family
                ? $sf->children()->filter(static fn (Individual $c): bool => $c->xref() !== $individual->xref())->count() : 0,
            'canEdit'  => $individual->canEdit(),
            'gaps'     => $show ? $this->researchGaps($individual) : null,
        ];

        if ($individual->canEdit()) {
            $data['addFather'] = route(AddParentToIndividualPage::class, ['tree' => $tree->name(), 'xref' => $individual->xref(), 'sex' => 'M']);
            $data['addMother'] = route(AddParentToIndividualPage::class, ['tree' => $tree->name(), 'xref' => $individual->xref(), 'sex' => 'F']);
        }

        return $data;
    }

    /**
     * @return array<string,mixed>
     */
    private function familyJson(Family $family): array
    {
        $husband = $family->husband();
        $wife    = $family->wife();

        return [
            'id'       => $family->xref(),
            'husb'     => $husband instanceof Individual ? $husband->xref() : null,
            'wife'     => $wife instanceof Individual ? $wife->xref() : null,
            'children' => $family->children()->map(static fn (Individual $i): string => $i->xref())->values()->all(),
            'marriage' => $family->canShow() ? $this->eventJson($family->getMarriageDate(), $family->getMarriagePlace()) : null,
            // A marriage is recorded (with or without a date), so the chart may show the rings.
            // facts() applies webtrees' privacy rules to the marriage itself.
            'married'  => $family->canShow() && $family->facts(['MARR'])->isNotEmpty(),
            'url'      => $family->url(),
        ];
    }

    /**
     * @return array<string,mixed>|null
     */
    private function eventJson(Date $date, Place $place): ?array
    {
        $ok = $date->isOK();
        $pl = $place->gedcomName();

        if (!$ok && $pl === '') {
            return null;
        }

        return [
            'date'  => $ok ? $this->plain($date->display()) : '',
            'year'  => $ok ? $date->minimumDate()->year() : null,
            'place' => $pl,
            'short' => $pl !== '' ? $this->plain($place->shortName()) : '',
        ];
    }

    /**
     * @param array<string,mixed>|null $birth
     * @param array<string,mixed>|null $death
     */
    private function lifespan(?array $birth, ?array $death, bool $dead, bool $show, Individual $individual): string
    {
        if (!$show) {
            return $dead ? I18N::translate('Deceased') : I18N::translate('Living');
        }

        $b = $birth['year'] ?? null;
        $d = $death['year'] ?? null;

        // “Estimated dates for birth and death” (Control panel → Trees → Preferences)
        if ($individual->tree()->getPreference('SHOW_EST_LIST_DATES') === '1') {
            if ($b === null) {
                $est = $individual->getEstimatedBirthDate();
                $b   = $est->isOK() ? '≈' . $est->minimumDate()->year() : null;
            }
            if ($d === null && $dead) {
                $est = $individual->getEstimatedDeathDate();
                $d   = $est->isOK() ? '≈' . $est->minimumDate()->year() : null;
            }
        }

        if ($b === null && $d === null) {
            return $dead ? I18N::translate('Deceased') : I18N::translate('Living');
        }

        return ($b ?? '?') . '–' . ($d ?? ($dead ? '?' : I18N::translate('Living')));
    }

    /**
     * Tags chosen in “Other facts to show in charts”, excluding birth/death
     * events which the cards already show.
     *
     * @return array<string>
     */
    private function chartBoxTags(Tree $tree): array
    {
        preg_match_all('/\w+/', $tree->getPreference('CHART_BOX_TAGS'), $matches);

        return array_values(array_filter(
            $matches[0],
            static fn (string $tag): bool => !in_array($tag, Gedcom::BIRTH_EVENTS, true) && !in_array($tag, Gedcom::DEATH_EVENTS, true)
        ));
    }

    /**
     * The one extra line on a card: the first “chart fact” the person has,
     * otherwise their birthplace.
     *
     * @param array<string,mixed>|null $birth
     *
     * @return array<string,string>|null
     */
    private function extraLine(Individual $individual, ?array $birth): ?array
    {
        $facts = $this->chartFacts($individual);
        if ($facts !== []) {
            return $facts[0];
        }

        if ($birth !== null && ($birth['short'] ?? '') !== '') {
            return ['label' => I18N::translate('Birth'), 'text' => $birth['short']];
        }

        return null;
    }

    /**
     * Every “chart fact” the person has, for the detailed cards.
     *
     * @return list<array{label:string,text:string}>
     */
    private function chartFacts(Individual $individual): array
    {
        $list = [];
        foreach ($this->chartBoxTags($individual->tree()) as $tag) {
            $fact = $individual->facts([$tag])->first();

            if ($fact instanceof Fact) {
                $value = trim($this->plain($fact->value()));
                if ($value === 'Y' || str_starts_with($value, '@')) {
                    $value = '';
                }
                $place = $fact->place()->gedcomName() !== '' ? $this->plain($fact->place()->shortName()) : '';
                $date  = $fact->date()->isOK() ? (string) $fact->date()->minimumDate()->year() : '';
                $text  = $value !== '' ? $value : trim($date . ' ' . $place);

                if ($text !== '') {
                    $list[] = ['label' => $this->plain($fact->label()), 'text' => $text];
                }
            }
        }

        return $list;
    }

    private function ageAtDeath(Individual $individual): ?int
    {
        $birth = $individual->getBirthDate();
        $death = $individual->getDeathDate();

        if (!$birth->isOK() || !$death->isOK()) {
            return null;
        }

        $age = (new Age($birth, $death))->ageYears();

        return $age >= 0 && $age < 130 ? $age : null;
    }

    /**
     * True when the birth or death date is not an exact day (about, estimated, before,
     * after, between, or only a year or month), so the age can only be approximate.
     */
    private function ageIsApproximate(Individual $individual): bool
    {
        foreach ([$individual->getBirthDate(), $individual->getDeathDate()] as $date) {
            if ($date->qual1 !== '' || $date->minimumJulianDay() !== $date->maximumJulianDay()) {
                return true;
            }
        }

        return false;
    }

    /**
     * In English, turn webtrees' “paternal great ×4 grandmother” into
     * “4× great-grandmother” plus “on your father's side”. Other languages keep webtrees' wording.
     *
     * @return array{0:string,1:string} relationship, side ('' when there is none)
     */
    private function tidyRelationship(string $name): array
    {
        if ($name === '' || !str_starts_with(I18N::languageTag(), 'en')) {
            return [$name, ''];
        }

        $side = '';
        if (preg_match('/^(paternal|maternal)[\s-]+(.+)$/iu', $name, $match) === 1) {
            $side = strtolower($match[1]) === 'paternal'
                ? I18N::translate('on your father’s side')
                : I18N::translate('on your mother’s side');
            $name = $match[2];
        }

        // “great ×4 grandmother” → “4× great-grandmother”
        $name = preg_replace('/\bgreat\s*×\s*(\d+)\s+(grand\w+|uncle|aunt|nephew|niece)/u', '$1× great-$2', $name) ?? $name;

        return [$name, $side];
    }

    /**
     * What is missing from a person's record, for the “research gaps” view.
     *
     * @return list<string>
     */
    private function researchGaps(Individual $individual): array
    {
        $gaps = [];

        // Birth (or christening / baptism, which webtrees counts as a birth date).
        if (!$individual->getBirthDate()->isOK()) {
            $gaps[] = 'birthDate';
        }
        if ($individual->getBirthPlace()->gedcomName() === '') {
            $gaps[] = 'birthPlace';
        }

        // Death, only for people known or presumed to have died.
        if ($individual->isDead()) {
            if (!$individual->getDeathDate()->isOK()) {
                $gaps[] = 'deathDate';
            }
            if ($individual->getDeathPlace()->gedcomName() === '') {
                $gaps[] = 'deathPlace';
            }
        }

        if ($individual->childFamilies()->isEmpty()) {
            $gaps[] = 'parents';
        }

        // No source citation anywhere in the record.
        if (preg_match('/\n\d SOUR /', $individual->privatizeGedcom(Auth::accessLevel($individual->tree()))) !== 1) {
            $gaps[] = 'sources';
        }

        return $gaps;
    }

    /**
     * “Age of parents next to child’s birthdate” (Control panel → Trees → Preferences)
     *
     * @return list<array{sex:string,age:int,died:bool}>
     */
    private function parentsAge(Individual $individual, Date $birth_date): array
    {
        if ($individual->tree()->getPreference('SHOW_PARENTS_AGE') !== '1' || !$birth_date->isOK()) {
            return [];
        }

        // Ages of the birth parents (not adoptive or foster parents).
        $family = $this->parentFamily($individual);
        if (!$family instanceof Family) {
            return [];
        }

        $ages = [];
        foreach ($family->spouses() as $parent) {
            if ($parent->canShow() && $parent->getBirthDate()->isOK()) {
                $death  = $parent->getDeathDate();
                $margin = $parent->sex() === 'F' ? 90 : 0;
                $ages[] = [
                    'sex'  => $parent->sex(),
                    'age'  => (new Age($parent->getBirthDate(), $birth_date))->ageYears(),
                    'died' => $death->isOK() && $death->maximumJulianDay() < $birth_date->minimumJulianDay() + $margin,
                ];
            }
        }

        return $ages;
    }

    /**
     * The parents to follow: a requested family, else the birth family
     * (no pedigree type, or “birth”), else the first one.
     */
    private function parentFamily(Individual $individual, string $famc = ''): ?Family
    {
        $families = $individual->childFamilies();
        $types    = $this->pedigreeTypes($individual);

        if ($famc !== '') {
            $chosen = $families->first(static fn (Family $f): bool => $f->xref() === $famc);
            if ($chosen instanceof Family) {
                return $chosen;
            }
        }

        $birth = $families->first(static fn (Family $f): bool => in_array($types[$f->xref()] ?? '', ['', PedigreeLinkageType::VALUE_BIRTH], true));

        return $birth ?? $families->first();
    }

    /**
     * Pedigree type (BIRTH, ADOPTED, FOSTER, …) of each family a person is a child in.
     *
     * @return array<string,string>
     */
    private function pedigreeTypes(Individual $individual): array
    {
        $types = [];
        foreach ($individual->facts(['FAMC']) as $fact) {
            $xref = trim($fact->value(), '@');
            $types[$xref] = strtoupper(trim($fact->attribute('PEDI')));
        }

        return $types;
    }

    /**
     * @return array<string,array{type:string,label:string}>
     */
    private function parentLinks(Individual $individual): array
    {
        $labels = array_map($this->plain(...), Registry::elementFactory()->make('INDI:FAMC:PEDI')->values());
        $types  = $this->pedigreeTypes($individual);
        $links  = [];
        foreach ($individual->childFamilies() as $family) {
            $type  = $types[$family->xref()] ?? '';
            $label = $labels[$type] ?? ucfirst(strtolower($type));
            $links[$family->xref()] = ['type' => $type, 'label' => $label !== '' ? $label : ($labels[PedigreeLinkageType::VALUE_BIRTH] ?? 'Birth')];
        }

        return $links;
    }

    /**
     * The signed-in user's own individual record in this tree, if linked.
     */
    // The person webtrees itself starts charts on for this visitor, if they may see them.
    private function startXref(Tree $tree): string
    {
        // An empty tree gives a placeholder record that doesn't exist: no button then.
        $start = Registry::individualFactory()->make($tree->significantIndividual(Auth::user())->xref(), $tree);

        return $start instanceof Individual && $start->canShow() ? $start->xref() : '';
    }

    private function myXref(Tree $tree): string
    {
        $user = Auth::user();
        if (!Auth::check()) {
            return '';
        }

        $xref = (string) $tree->getUserPreference($user, UserInterface::PREF_TREE_ACCOUNT_XREF);
        $me   = $xref !== '' ? Registry::individualFactory()->make($xref, $tree) : null;

        return $me instanceof Individual && $me->canShow() ? $xref : '';
    }

    /* ------------------------------------------------------------------
     * JSON: how two people are related
     * ------------------------------------------------------------------ */

    public function getRelationshipAction(ServerRequestInterface $request): ResponseInterface
    {
        $tree  = Validator::attributes($request)->tree();
        $user  = Validator::attributes($request)->user();
        $xref1 = Validator::queryParams($request)->isXref()->string('a');
        $xref2 = Validator::queryParams($request)->isXref()->string('b');

        $this->checkAccess($tree, $user);
        $one = Auth::checkIndividualAccess(Registry::individualFactory()->make($xref1, $tree), false, true);
        $two = Auth::checkIndividualAccess(Registry::individualFactory()->make($xref2, $tree), false, true);

        $chart = Registry::container()->get(ModuleService::class)
            ->findByComponent(ModuleChartInterface::class, $tree, $user)
            ->first(static fn (ModuleChartInterface $m): bool => $m instanceof RelationshipsChartModule);
        $chart_url = $chart instanceof RelationshipsChartModule
            ? $chart->chartUrl($one, ['xref2' => $two->xref()])
            : '';

        $path = $this->shortestPath($tree, $one->xref(), $two->xref());

        if ($path === []) {
            return response([
                'found'    => false,
                'sentence' => $this->plain(I18N::translate('No relationship found')),
                'path'     => [],
                'chartUrl' => $chart_url,
            ]);
        }

        // Turn the path into records, respecting privacy.
        $nodes = [];
        foreach ($path as $n => $xref) {
            $record = $n % 2 === 0 ? Registry::individualFactory()->make($xref, $tree) : Registry::familyFactory()->make($xref, $tree);
            if (!$record instanceof GedcomRecord || !$record->canShow()) {
                // Answer exactly as if they weren't related, so the reply doesn't reveal
                // that a hidden connection exists.
                return response([
                    'found'    => false,
                    'sentence' => $this->plain(I18N::translate('No relationship found')),
                    'path'     => [],
                    'chartUrl' => $chart_url,
                ]);
            }
            $nodes[] = $record;
        }

        // The name says what the second person is to the first: “John is Thomas’s father”.
        $name = $this->plain(Registry::container()->get(RelationshipService::class)->nameFromPath($nodes, I18N::language()));

        return response([
            'found'    => true,
            'name'     => $name,
            'short'    => preg_replace('/^(paternal|maternal)[\s-]+/iu', '', $this->tidyRelationship($name)[0]) ?? $name,
            'sentence' => strtr($this->plain(I18N::translate('%1$s is the %2$s of %3$s', "\x01", "\x02", "\x03")), ["\x01" => $this->nameText($two), "\x02" => $name, "\x03" => $this->nameText($one)]),
            'path'     => $path,
            'chartUrl' => $chart_url,
        ]);
    }

    /**
     * What the second person is to the first (“paternal great-grandmother”),
     * or '' if they are not related or the path is private.
     */
    private function relationshipName(Tree $tree, string $from, string $to): string
    {
        $path = $this->shortestPath($tree, $from, $to);
        if (count($path) < 3) {
            return '';
        }

        $nodes = [];
        foreach ($path as $n => $xref) {
            $record = $n % 2 === 0 ? Registry::individualFactory()->make($xref, $tree) : Registry::familyFactory()->make($xref, $tree);
            if (!$record instanceof GedcomRecord || !$record->canShow()) {
                return '';
            }
            $nodes[] = $record;
        }

        return $this->plain(Registry::container()->get(RelationshipService::class)->nameFromPath($nodes, I18N::language()));
    }

    /**
     * Shortest chain person → family → person … between two people,
     * following parent, child and spouse links.
     *
     * @return list<string> alternating individual and family xrefs, or [] if none
     */
    private function shortestPath(Tree $tree, string $from, string $to): array
    {
        if ($from === $to) {
            return [$from];
        }

        $links = DB::table('link')
            ->where('l_file', '=', $tree->id())
            ->whereIn('l_type', ['FAMS', 'FAMC'])
            ->select(['l_from', 'l_to'])
            ->get();

        $graph = [];
        foreach ($links as $link) {
            $graph[$link->l_from][] = $link->l_to;   // person → family
            $graph[$link->l_to][]   = $link->l_from; // family → person
        }

        $previous = [$from => ''];
        $queue    = [$from];
        for ($i = 0; $i < count($queue); $i++) {
            $node = $queue[$i];
            if ($node === $to) {
                break;
            }
            foreach ($graph[$node] ?? [] as $next) {
                if (!array_key_exists($next, $previous)) {
                    $previous[$next] = $node;
                    $queue[]         = $next;
                }
            }
        }

        if (!array_key_exists($to, $previous)) {
            return [];
        }

        $path = [];
        for ($node = $to; $node !== ''; $node = $previous[$node]) {
            $path[] = $node;
        }

        return array_reverse($path);
    }

    // Text for the page's script, which escapes it itself: no tags, no HTML entities.
    private function plain(string $html): string
    {
        return html_entity_decode(strip_tags($html), ENT_QUOTES, 'UTF-8');
    }

    /**
     * A person's full name as text, with any nickname in quotation marks as webtrees shows it
     * (webtrees marks it <q class="wt-nickname">, which strip_tags would lose).
     */
    private function nameText(Individual $individual): string
    {
        return $this->cleanName(strip_tags($this->quoteNicknames($individual->fullName())));
    }

    private function quoteNicknames(string $html): string
    {
        return preg_replace('/<q class="wt-nickname">(.*?)<\/q>/s', '“$1”', $html) ?? $html;
    }

    /**
     * The given names for a card, with the nickname that webtrees shows in the full name.
     * webtrees leaves the nickname out of the given names (GIVN), so for a name with one the
     * card uses the full name without the surname, which keeps the nickname where it's written
     * (“Gordon “Gordy” R”).
     */
    private function withNicknames(string $given, Individual $individual): string
    {
        $full  = $individual->fullName();
        if (!str_contains($full, 'wt-nickname')) {
            return $given;
        }
        $rest = preg_replace('/<span class="SURN">.*?<\/span>/s', ' ', $this->quoteNicknames($full)) ?? '';
        $rest = $this->cleanName(strip_tags($rest));

        return $rest !== '' ? $rest : $given;
    }

    private function cleanName(string $name): string
    {
        $name = str_replace(['@N.N.', '@P.N.'], ['…', '…'], $name);

        return trim(preg_replace('/\s+/', ' ', html_entity_decode($name, ENT_QUOTES, 'UTF-8')) ?? '');
    }

    /**
     * UI text for the JavaScript. Where these match strings in webtrees core,
     * they will automatically appear in the user's language.
     *
     * @return array<string,string>
     */
    private function strings(): array
    {
        // webtrees' translations can hold HTML entities (Dutch “persoons&shy;record”): plain text here.
        return array_map(fn (string $text): string => $this->plain($this->localSpelling($text)), [
            'search'      => I18N::translate('Search'),
            'findPerson'  => I18N::translate('Find an individual'),
            'noResults'   => I18N::translate('No results found.'),
            'zoomIn'      => I18N::translate('Zoom in'),
            'zoomOut'     => I18N::translate('Zoom out'),
            'fit'         => I18N::translate('Show the whole tree'),
            'showCenter'  => I18N::translate('Show the center person'),
            /* I18N: %s is a person’s name */
            'showCenterN' => I18N::translate('Show the center person (%s)', '%s'),
            'me'          => I18N::translate('Me'),
            'start'       => I18N::translate('Start'),
            /* I18N: %s is the visitor’s own name */
            'findMe'      => I18N::translate('Find me (%s)', '%s'),
            /* I18N: %s is a person’s name */
            'findStart'   => I18N::translate('Find the tree’s starting person (%s)', '%s'),
            'finding'     => I18N::translate('Finding…'),
            'stillWorking' => I18N::translate('Still working. Your server is taking a while…'),
            'showOtherChild'    => I18N::translate('Show the other child'),
            /* I18N: %s is a number */
            'showOtherChildren' => I18N::translate('Show the other %s children', '%s'),
            'recent'      => I18N::translate('Recent'),
            'clear'       => I18N::translate('Clear'),
            'centerTag'   => I18N::translate('Center'),
            'fullscreen'  => I18N::translate('Full screen'),
            'settings'    => I18N::translate('Preferences'),
            'ancestors'   => I18N::translate('Ancestors'),
            'descendants' => I18N::translate('Descendants'),
            'generations' => I18N::translate('Generations'),
            'siblings'    => I18N::translate('Siblings'),
            'dark'        => I18N::translate('Dark mode'),
            'layout'      => I18N::translate('Layout'),
            'allSpouses'  => I18N::translate('Show all spouses'),
            'oneSpouse'   => I18N::translate('Show one spouse'),
            'spAll'       => I18N::translate('All'),
            'spOne'       => I18N::translate('One each'),
            'spShown'     => I18N::translate('Shown'),
            'spNone'      => I18N::translate('Hidden'),
            'showSpouse'  => I18N::translate('Show spouse'),
            'hideSpouses' => I18N::translate('Hide spouses'),
            'relToMe'     => I18N::translate('Relationship to me'),
            'about'       => I18N::translate('about'),
            'relTo'       => I18N::translate('Relationship to…'),
            'moreTools'   => I18N::translate('More'),
            'aboutBrand'  => I18N::translate('About MBL Charts'),
            'dedication'  => I18N::translate('MBL are the initials of the author’s father, who spent years traveling and researching his family’s history, especially in his retirement. MBL Charts is made in his memory.'),
            'versionN'    => I18N::translate('Version %s', '%s'),
            'userGuide'   => I18N::translate('User guide'),
            'madeWith'    => I18N::translate('Made with MBL Charts'),
            'tourSetNarrow' => I18N::translate('The ⋯ menu has the other tools: Preferences changes the layout, card size and dark mode, and Help shows this again.'),
            'showFamilyOf'   => I18N::translate('Show %s’s parents and family', '%s'),
            'showChildrenOf' => I18N::translate('Show %s’s children', '%s'),
            'relSelf'     => I18N::translate('Pick someone else'),
            'addEvent'    => I18N::translate('Add an event'),
            'addEventMore' => I18N::translate('Other events…'),
            'addEventNote' => I18N::translate('Opens the webtrees form. After saving, you’ll be on their webtrees page.'),
            'genRail'     => I18N::translate('Generation labels'),
            'genSame'     => I18N::translate('Same generation'),
            'genCenter'   => I18N::translate('as the center person'),
            'genUp'       => I18N::translate('%s up', '%s'),
            'genDown'     => I18N::translate('%s down', '%s'),
            'genParents'            => I18N::translate('Parents’ generation'),
            'genGrandparents'       => I18N::translate('Grandparents’ generation'),
            'genGreatGrandparents'  => I18N::translate('Great-grandparents’ generation'),
            'genNGreatGrandparents' => I18N::translate('%s× great-grandparents’ generation', '%s'),
            'genChildren'            => I18N::translate('Children’s generation'),
            'genGrandchildren'       => I18N::translate('Grandchildren’s generation'),
            'genGreatGrandchildren'  => I18N::translate('Great-grandchildren’s generation'),
            'genNGreatGrandchildren' => I18N::translate('%s× great-grandchildren’s generation', '%s'),
            'showGen'     => I18N::translate('Show %s', '%s'),
            'showFewer'   => I18N::translate('Show one generation fewer'),
            'gParents'                => I18N::translate('parents'),
            'gGrandparents'           => I18N::translate('grandparents'),
            'gGreatGrandparents'      => I18N::translate('great-grandparents'),
            'gGreatGreatGrandparents' => I18N::translate('great-great-grandparents'),
            'gNGreatGrandparents'     => I18N::translate('%s× great-grandparents', '%s'),
            'gChildren'                => I18N::translate('children'),
            'gGrandchildren'           => I18N::translate('grandchildren'),
            'gGreatGrandchildren'      => I18N::translate('great-grandchildren'),
            'gGreatGreatGrandchildren' => I18N::translate('great-great-grandchildren'),
            'gNGreatGrandchildren'     => I18N::translate('%s× great-grandchildren', '%s'),
            'showOnTree'  => I18N::translate('Show on tree'),
            'notRelated'  => I18N::translate('No relationship found'),
            'relHint'     => I18N::translate('Drop on another person to see how they are related'),
            'relChart'    => I18N::translate('Relationship chart'),
            'pathLong'    => I18N::translate('This path is too long to open in the tree, so it’s shown on its own.'),
            'pathShape'   => I18N::translate('This path runs through another family’s line, which the tree can’t open from here, so it’s shown on its own.'),
            'backToTree'  => I18N::translate('Back to the tree'),
            'help'        => I18N::translate('Help'),
            'gapsView'    => I18N::translate('Research gaps'),
            'treeView'    => I18N::translate('Tree'),
            'timelineView'=> I18N::translate('Timeline'),
            'spSwitchOn'  => I18N::translate('Spouses shown: every marriage, with its children. Turn off to see only the family line.'),
            'spSwitchOff' => I18N::translate('Spouses hidden: only the family line of the person in the center, relatives by birth or adoption, with no one who married in. Turn on to show husbands, wives and partners.'),
            'worldEvents' => I18N::translate('World events'),
            'tlYourGen'   => I18N::translate('Same generation'),
            'tlGrandparents' => I18N::translate('Grandparents'),
            'tlGreatGrandparents' => I18N::translate('Great-grandparents'),
            'tlGrandchildren' => I18N::translate('Grandchildren'),
            'tlGreatGrandchildren' => I18N::translate('Great-grandchildren'),
            'tlNoDates'   => I18N::translate('Dates not known'),
            'gapsNone'    => I18N::translate('Nothing missing'),
            'gapBirthDate'  => I18N::translate('Birth date'),
            'gapBirthPlace' => I18N::translate('Birth place'),
            'gapDeathDate'  => I18N::translate('Death date'),
            'gapDeathPlace' => I18N::translate('Death place'),
            'gapParents'    => I18N::translate('Parents'),
            'gapSources'    => I18N::translate('Sources'),
            'gapsMissing'   => I18N::translate('Missing'),
            'gapsCount'     => I18N::translate('Count as a gap'),
            'gapsAll'       => I18N::translate('All'),
            'gapsNoneSel'   => I18N::translate('None'),
            'tourTitle'   => I18N::translate('Welcome to MBL Charts'),
            'tourIntro'   => I18N::translate('Explore your family like a map.'),
            'tourMove'    => I18N::translate('Drag to move around. Scroll or pinch to zoom.'),
            'tourMoveT'   => I18N::translate('Drag to move around. Pinch to zoom.'),
            'tourTap'     => I18N::translate('Tap anyone to see their profile, and how they are related to you.'),
            'tourGrow'    => I18N::translate('Arrows and the children chips (⚭ 1970 · 2 ▾) show more of the family. The people button on an ancestor shows their brothers and sisters.'),
            'tourRel'     => I18N::translate('Hold Ctrl (⌘ on a Mac) and drag one person onto another to see how they are related.'),
            'tourRelT'    => I18N::translate('Press and hold a person, then drag them onto another to see how they are related.'),
            'tourSet'     => I18N::translate('The ⚙︎ button changes the layout, card size and dark mode. The ? button shows this again.'),
            'tourGo'      => I18N::translate('Start exploring'),
            'tourGuide'   => I18N::translate('Read the full guide'),
            'showSiblings'=> I18N::translate('Show brothers and sisters'),
            'hideSiblings'=> I18N::translate('Hide brothers and sisters'),
            'otherParents'=> I18N::translate('Show other parents'),
            'familyView'  => I18N::translate('Family'),
            'pedigree'    => I18N::translate('Pedigree'),
            'right'       => I18N::translate('Right'),
            'left'        => I18N::translate('Left'),
            'upDir'       => I18N::translate('Up'),
            'downDir'     => I18N::translate('Down'),
            'parents'     => I18N::translate('Parents'),
            'spouses'     => I18N::translate('Spouses'),
            'children'    => I18N::translate('Children'),
            'spouse'      => I18N::translate('Spouse'),
            'events'      => I18N::translate('Events'),
            'born'        => I18N::translate('Birth'),
            'died'        => I18N::translate('Death'),
            'married'     => I18N::translate('Marriage'),
            'profile'     => I18N::translate('View profile'),
            'center'      => I18N::translate('Center the tree here'),
            'close'       => I18N::translate('close'),
            'addFather'   => I18N::translate('Add a father'),
            'addMother'   => I18N::translate('Add a mother'),
            'addSpouse'   => I18N::translate('Add a spouse'),
            'addChild'    => I18N::translate('Add a child'),
            'father'      => I18N::translate('Father'),
            'mother'      => I18N::translate('Mother'),
            'unknown'     => I18N::translate('Unknown'),
            'more'        => I18N::translate('Show more'),
            'moreUp'      => I18N::translate('Show more ancestors'),
            'moreDown'    => I18N::translate('Show more descendants'),
            'oneChild'          => I18N::translate('1 child'),
            'nChildren'         => I18N::translate('%s children', '%s'),
            'showTheirChild'    => I18N::translate('Show their child'),
            'showTheirChildren' => I18N::translate('Show their %s children', '%s'),
            'hideTheirChildren' => I18N::translate('Hide their children'),
            'hideChildrenOf'    => I18N::translate('Hide %s’s children', '%s'),
            'otherSpouse' => I18N::translate('Show another spouse'),
            'loading'     => I18N::translate('Loading…'),
            'charts'      => I18N::translate('Charts'),
            'print'       => I18N::translate('Print'),
            'aged'        => I18N::translate('Age'),
            'bornShort'   => I18N::translate('b.'),
            'diedShort'   => I18N::translate('d.'),
            'compact'     => I18N::translate('Compact cards'),
            'nickCards'   => I18N::translate('Nicknames on cards'),
            'openFull'    => I18N::translate('Full screen'),
            'error'       => I18N::translate('An error occurred.'),
            'potential'   => I18N::translate('Add'),
        ]);
    }

    /**
     * True when the visitor reads webtrees in British-style English (United Kingdom, Australia…).
     * The module is written in American English, like webtrees itself.
     */
    private function britishEnglish(): bool
    {
        $language = I18N::languageTag();

        return str_starts_with($language, 'en-') && $language !== 'en-US';
    }

    /**
     * Our own text is American English. For British-style English, swap the few words that differ.
     */
    private function localSpelling(string $text): string
    {
        if (!$this->britishEnglish()) {
            return $text;
        }

        static $words = [
            'center' => 'centre', 'centered' => 'centred', 'centers' => 'centres', 'centering' => 'centring',
            'color' => 'colour', 'colors' => 'colours', 'colored' => 'coloured',
            'gray' => 'grey', 'favorite' => 'favourite', 'favorites' => 'favourites',
            'organize' => 'organise', 'organized' => 'organised', 'behavior' => 'behaviour',
            'honor' => 'honour', 'license' => 'licence', 'labeled' => 'labelled',
        ];

        return preg_replace_callback('/\\b[A-Za-z]+\\b/u', static function (array $match) use ($words): string {
            $word = $match[0];
            $lower = strtolower($word);
            if (!isset($words[$lower])) {
                return $word;
            }
            $british = $words[$lower];

            return ctype_upper($word) ? strtoupper($british) : (ctype_upper($word[0]) ? ucfirst($british) : $british);
        }, $text) ?? $text;
    }
}

/**
 * The set of people and families to send to the browser.
 */
final class Graph
{
    /** @var array<string,Individual> */
    public array $people = [];

    /** @var array<string,Family> */
    public array $families = [];

    public function addPerson(Individual $individual): void
    {
        $this->people[$individual->xref()] = $individual;
    }

    public function addFamily(Family $family): void
    {
        $this->families[$family->xref()] = $family;
    }
}
